"""Explicit-budget Train/Dev branches using the existing PRNet asset loader.

No Test access. CLI preflight is read-only unless --execute is supplied.
Historical PRNet continuation and evaluation remain separate.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import nullcontext
import copy
import hashlib
import json
import math
from pathlib import Path
import random
import tempfile

import cv2
import numpy as np
import pandas as pd
import torch

from cdcn_prnet_train_pilot import (
    load_frame, load_videos, normalized_rgb, publish_recovery, sample_training_frame,
)
from cdcn_prnet_smoke import sha
from deepface_pad.models import OfficialCDCN, OfficialCDCNWithDepthHead
from deepface_pad.oulu_metrics import oulu_metrics
from deepface_pad.progress import Progress
from deepface_pad.train import _loss, _set_stage, load_initial_weights


FORMAT = "cdcn-prnet-branches-v1"
ACCESS_TYPES = {1: "live", 2: "print1", 3: "print2", 4: "replay1", 5: "replay2"}
ROOT = Path(__file__).resolve().parents[1]
SOURCE_FILES = (
    "scripts/cdcn_prnet_branches.py", "scripts/cdcn_prnet_train_pilot.py",
    "scripts/cdcn_prnet_expanded.py", "scripts/cdcn_prnet_smoke.py",
    "src/deepface_pad/train.py", "src/deepface_pad/losses.py",
    "src/deepface_pad/models/cdcn_official.py", "src/deepface_pad/models/depth_head.py",
    "src/deepface_pad/models/cdcn_depth_head.py", "src/deepface_pad/oulu_metrics.py",
    "src/deepface_pad/metrics.py",
)


def source_digest():
    h = hashlib.sha256()
    for name in SOURCE_FILES:
        h.update(name.encode())
        h.update((ROOT / name).read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


def positive_int(value):
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def validate_config(config):
    required = {"profile", "assets", "protocol", "initial_checkpoint", "initial_checkpoint_sha256",
                "model", "seed", "batch", "workers", "dev_every", "checkpoint_every", "loss", "stages"}
    if set(config) != required:
        raise ValueError(f"config keys differ: missing={required - set(config)}, extra={set(config) - required}")
    if config["model"] not in {"depth", "head"} or config["profile"] not in {"pilot", "expanded", "full"}:
        raise ValueError("declare model depth/head and asset profile")
    if not isinstance(config["seed"], int) or isinstance(config["seed"], bool) or config["seed"] < 0:
        raise ValueError("declare a nonnegative integer seed")
    for key in ("batch", "workers", "dev_every", "checkpoint_every"):
        if not positive_int(config[key]):
            raise ValueError(f"declare positive integer {key}; no implicit training budget")
    stages = config["stages"]
    if not isinstance(stages, list) or not stages:
        raise ValueError("declare stages and their budgets")
    names = [s.get("name") for s in stages]
    allowed = [["joint"]] if config["model"] == "depth" else [["head"], ["joint"], ["depth", "head", "joint"]]
    if names not in allowed:
        raise ValueError("unsupported stage sequence for this model")
    for stage in stages:
        if set(stage) != {"name", "epochs", "lr", "weight_decay", "scheduler"}:
            raise ValueError("each stage requires name, epochs, lr, weight_decay and scheduler")
        if not positive_int(stage["epochs"]):
            raise ValueError("stage epochs must be explicitly specified and positive")
        for key in ("lr", "weight_decay"):
            value = stage[key]
            if isinstance(value, bool) or not isinstance(value, (float, int)) or not math.isfinite(value):
                raise ValueError(f"invalid stage {key}")
            if value < 0 or (key == "lr" and value == 0):
                raise ValueError(f"invalid stage {key}")
        schedule = stage["scheduler"]
        if schedule is not None:
            if (not isinstance(schedule, dict) or set(schedule) != {"step_size", "gamma"}
                    or not positive_int(schedule["step_size"])
                    or not isinstance(schedule["gamma"], (float, int))
                    or isinstance(schedule["gamma"], bool) or not math.isfinite(schedule["gamma"])
                    or schedule["gamma"] <= 0):
                raise ValueError("scheduler must be null or explicit StepLR step_size/gamma")
    loss = config["loss"]
    expected = {"implementation", "lambda_abs", "lambda_contrast", "lambda_cls", "classification"}
    if loss.get("classification") == "focal":
        expected |= {"alpha", "gamma"}
    if (set(loss) != expected or loss.get("implementation") != "official_cdcn"
            or loss.get("classification") not in {"bce", "focal"}):
        raise ValueError("declare official_cdcn loss and all coefficients explicitly")
    for key in ("lambda_abs", "lambda_contrast", "lambda_cls"):
        if (isinstance(loss[key], bool) or not isinstance(loss[key], (float, int))
                or not math.isfinite(loss[key]) or loss[key] < 0):
            raise ValueError("loss coefficients must be finite and nonnegative")
    uses_depth = any(stage["name"] != "head" for stage in stages)
    if (uses_depth and loss["lambda_abs"] + loss["lambda_contrast"] <= 0
            or config["model"] == "head" and loss["lambda_cls"] <= 0):
        raise ValueError("active depth/classification losses require positive coefficients")
    if loss["classification"] == "focal":
        if not (0 < loss["alpha"] < 1 and math.isfinite(loss["gamma"]) and loss["gamma"] >= 0):
            raise ValueError("declare Focal alpha in (0,1) and finite gamma >= 0")
    if len(config["initial_checkpoint_sha256"]) != 64:
        raise ValueError("initial checkpoint SHA-256 is required")
    return config


def preflight(config):
    validate_config(config)
    root = Path(config["assets"])
    if sha(Path(config["initial_checkpoint"])) != config["initial_checkpoint_sha256"]:
        raise ValueError("initial checkpoint differs from declared SHA-256")
    protocol = Path(config["protocol"]) if config["protocol"] else None
    splits = load_videos(root, config["profile"], protocol)
    assets_hash = hashlib.sha256()
    rows = [row for split in sorted(splits) for video in sorted(splits[split]) for row in splits[split][video]]
    with Progress("Verify PRNet RGB/depth/bbox", len(rows), "frames") as progress:
        for done, row in enumerate(rows, 1):
            prefix = f"{row['video_id']}_{row['frame_id']:03d}"
            for kind, suffix in (("images", "_scene.jpg"), ("images", "_scene.dat"), ("maps", "_depth1D.jpg")):
                relative = Path(row["split"]) / kind / row["video_id"] / (prefix + suffix)
                assets_hash.update(relative.as_posix().encode())
                assets_hash.update(sha(root / relative).encode())
            progress.update(done)
    binding = {"format": FORMAT, "config": config, "source_sha256": source_digest(),
               "assets_manifest_sha256": sha(root / "smoke_summary.json"),
               "assets_content_sha256": assets_hash.hexdigest(),
               "protocol_sha256": sha(protocol) if protocol else None,
               "scoring": "mean predicted depth or sigmoid head, then mean over video frames",
               "threshold": "near-EER on Dev, live iff score >= threshold",
               "selection": "min Dev ACER max(print,replay); depth warm-up uses Dev depth loss; earliest tie"}
    summary = {"binding": binding, "videos": {k: len(v) for k, v in splits.items()},
               "optimizer_updates": sum(s["epochs"] for s in config["stages"])
                                    * math.ceil(len(splits["Train"]) / config["batch"]),
               "precision": "fp32", "scope": "benchmark" if config["profile"] == "full" else "pilot"}
    return splits, summary


def build_model(kind):
    return OfficialCDCNWithDepthHead(theta=0.7) if kind == "head" else OfficialCDCN(theta=0.7)


def cpu_weights(model):
    return {key: value.detach().cpu().clone() for key, value in model.state_dict().items()}


def optimizer_for(model, stage):
    _set_stage(model, stage["name"])
    optimizer = torch.optim.Adam((p for p in model.parameters() if p.requires_grad),
                                 lr=stage["lr"], weight_decay=stage["weight_decay"])
    spec = stage["scheduler"]
    scheduler = None if spec is None else torch.optim.lr_scheduler.StepLR(optimizer, **spec)
    return optimizer, scheduler


def training_batches(root, videos, rng, batch_size, workers, pool):
    # Retain the original PRNet sampling and ordered parallel results.
    shuffled = rng.permutation(sorted(videos))
    for start in range(0, len(shuffled), batch_size):
        names = shuffled[start:start + batch_size]
        if workers == 1:
            samples = [sample_training_frame(root, videos[name], rng) for name in names]
        else:
            seeds = rng.integers(0, 2**63, size=len(names))
            jobs = [pool.submit(sample_training_frame, root, videos[name], np.random.default_rng(seed))
                    for name, seed in zip(names, seeds)]
            samples = [job.result() for job in jobs]
        images, targets = zip(*samples)
        labels = torch.tensor([int(videos[name][0]["access"] == 1) for name in names], dtype=torch.float32)
        yield torch.stack(images), torch.stack(targets), labels


@torch.inference_mode()
def evaluate_dev(model, root, videos, config, stage, device):
    model.eval()
    frames, losses, count = [], 0.0, 0
    scorer = "head" if config["model"] == "head" and stage != "depth" else "depth_mean"
    with Progress("PRNet branches: Dev", len(videos), "videos") as progress:
        for done, (video, rows) in enumerate(sorted(videos.items()), 1):
            for start in range(0, len(rows), config["batch"]):
                chosen = rows[start:start + config["batch"]]
                loaded = [load_frame(root, row, 1.3) for row in chosen]
                images = torch.stack([normalized_rgb(image) for image, _ in loaded]).to(device)
                targets = torch.from_numpy(np.stack([
                    depth.astype(np.float32) / 255 if row["access"] == 1 else np.zeros_like(depth, dtype=np.float32)
                    for row, (_, depth) in zip(chosen, loaded)
                ]))[:, None].to(device)
                label = int(rows[0]["access"] == 1)
                output = model(images)
                batch = {"label": torch.full((len(chosen),), float(label), device=device), "depth": targets}
                value = _loss(config, output, batch, stage)
                scores = (torch.sigmoid(output["logit"]) if scorer == "head"
                          else output["depth"].flatten(1).mean(1))
                if not torch.isfinite(value) or not torch.isfinite(scores).all():
                    raise ValueError("non-finite Dev loss or score")
                losses += value.item() * len(chosen)
                count += len(chosen)
                for row, score in zip(chosen, scores.cpu().tolist()):
                    frames.append({"video_id": video, "frame_id": row["frame_id"], "label": label,
                                   "attack_type": ACCESS_TYPES[row["access"]], "score": score})
            progress.update(done)
    frame_scores = pd.DataFrame(frames)
    video_scores = frame_scores.groupby(["video_id", "label", "attack_type"], as_index=False, sort=True).score.mean()
    metrics = oulu_metrics(video_scores)
    return frame_scores, video_scores, {"loss": losses / count, "scorer": scorer, "metrics": metrics}


def atomic_json(path, value):
    part = path.with_suffix(path.suffix + ".part")
    part.write_text(json.dumps(value, indent=2, allow_nan=False), encoding="utf-8")
    part.replace(path)


def atomic_csv(path, frame):
    part = path.with_suffix(path.suffix + ".part")
    frame.to_csv(part, index=False)
    part.replace(path)


def write_checkpoint(state, local, destination):
    with Progress(f"Save PRNet {destination.name}"):
        publish_recovery(state, local, destination)


def save_state(state, local, output):
    write_checkpoint(state, local, output / "recovery.pt")
    atomic_json(output / "history.json", state["history"])
    print(f"BRANCH_RECOVERY stage={state['stage_index']} epoch={state['epoch']} {output / 'recovery.pt'}", flush=True)


def run(config, output, *, device, execute=False, resume=False):
    splits, summary = preflight(config)
    if not execute:
        return summary
    output, root, device = Path(output), Path(config["assets"]), torch.device(device)
    if device.type not in {"cpu", "cuda"} or (device.type == "cuda" and not torch.cuda.is_available()):
        raise ValueError("explicit available CPU/CUDA device is required")
    if resume:
        state = torch.load(output / "recovery.pt", map_location="cpu", weights_only=True)
        if state["binding"] != summary["binding"] or state["device"] != device.type:
            raise ValueError("resume requires unchanged plan, sources, inputs and device type")
    else:
        output.mkdir(parents=True, exist_ok=False)
        state = {"binding": summary["binding"], "device": device.type, "stage_index": 0, "epoch": 0,
                 "history": [], "selections": [], "best": None}
        atomic_json(output / "plan.json", summary)
    observations = list(state.get("environments", []))
    observations.append({"torch": str(torch.__version__), "opencv": cv2.__version__, "numpy": np.__version__,
                         "cuda": torch.version.cuda, "device": str(device),
                         "gpu": torch.cuda.get_device_name(device) if device.type == "cuda" else None,
                         "tf32_matmul": torch.backends.cuda.matmul.allow_tf32,
                         "tf32_cudnn": torch.backends.cudnn.allow_tf32})
    state["environments"] = observations
    cv2.setNumThreads(1)
    random.seed(config["seed"])
    torch.manual_seed(config["seed"])
    model = build_model(config["model"]).float().to(device)
    rng = np.random.default_rng(config["seed"])
    optimizer = scheduler = None
    if resume:
        model.load_state_dict(state["model"])
        if state["stage_index"] < len(config["stages"]):
            optimizer, scheduler = optimizer_for(model, config["stages"][state["stage_index"]])
            optimizer.load_state_dict(state["optimizer"])
            if scheduler is not None:
                scheduler.load_state_dict(state["scheduler"])
        rng.bit_generator.state = state["numpy_rng"]
        random.setstate(state["python_rng"])
        torch.set_rng_state(state["torch_rng"])
        if device.type == "cuda":
            torch.cuda.set_rng_state(state["cuda_rng"], device)
    else:
        load_initial_weights(model, config["initial_checkpoint"], device)
        optimizer, scheduler = optimizer_for(model, config["stages"][0])

    def capture(local):
        state.update(model=cpu_weights(model), optimizer=optimizer.state_dict() if optimizer else None,
                     scheduler=scheduler.state_dict() if scheduler else None,
                     numpy_rng=copy.deepcopy(rng.bit_generator.state), python_rng=random.getstate(),
                     torch_rng=torch.get_rng_state(),
                     cuda_rng=torch.cuda.get_rng_state(device) if device.type == "cuda" else None)
        save_state(state, local, output)

    # Retain the local mirror if Drive publishing fails; the raised error names it.
    # A TemporaryDirectory would erase the recovery file during exception cleanup.
    with nullcontext(tempfile.mkdtemp(prefix="prnet-branch-")) as temp, (
        ThreadPoolExecutor(max_workers=config["workers"]) if config["workers"] > 1 else nullcontext(None)
    ) as pool:
        local = Path(temp) / "recovery.pt"
        capture(local)
        while state["stage_index"] < len(config["stages"]):
            index = state["stage_index"]
            stage = config["stages"][index]
            name = stage["name"]
            if state["epoch"] == stage["epochs"]:
                best = state["best"]
                model.load_state_dict(best["model"])
                write_checkpoint({"model": best["model"], "binding": summary["binding"]},
                                 Path(temp) / "best.pt", output / f"stage-{index + 1:02d}-best.pt")
                state["selections"].append({k: v for k, v in best.items() if k != "model"})
                state.update(stage_index=index + 1, epoch=0, best=None)
                optimizer = scheduler = None
                if state["stage_index"] < len(config["stages"]):
                    optimizer, scheduler = optimizer_for(model, config["stages"][state["stage_index"]])
                capture(local)
                continue
            epoch = state["epoch"] + 1
            model.train()
            loss_sum = frames_seen = updates = 0
            total = len(splits["Train"])
            with Progress(f"PRNet branch {name} epoch {epoch}/{stage['epochs']}", total, "videos") as progress:
                for images, targets, labels in training_batches(root, splits["Train"], rng, config["batch"], config["workers"], pool):
                    optimizer.zero_grad(set_to_none=True)
                    output_values = model(images.to(device))
                    value = _loss(config, output_values, {"depth": targets.to(device), "label": labels.to(device)}, name)
                    if not torch.isfinite(value):
                        raise ValueError("non-finite training loss")
                    value.backward()
                    optimizer.step()
                    updates += 1
                    loss_sum += value.item() * len(labels)
                    frames_seen += len(labels)
                    progress.update(frames_seen)
            if scheduler is not None:
                scheduler.step()
            row = {"stage": index + 1, "name": name, "epoch": epoch, "train_loss": loss_sum / frames_seen,
                   "updates": updates, "frames": frames_seen}
            evaluated = epoch % config["dev_every"] == 0 or epoch == stage["epochs"]
            if evaluated:
                frames, videos, result = evaluate_dev(model, root, splits["Dev"], config, name, device)
                criterion = "depth_loss" if name == "depth" else "dev_acer"
                metric = result["loss"] if criterion == "depth_loss" else result["metrics"]["acer"]
                folder = output / f"stage-{index + 1:02d}-{name}" / f"epoch-{epoch:04d}"
                folder.mkdir(parents=True, exist_ok=True)
                atomic_csv(folder / "dev_frames.csv", frames)
                atomic_csv(folder / "dev_scores.csv", videos)
                atomic_json(folder / "metrics.json", result)
                snapshot = cpu_weights(model)
                write_checkpoint({"model": snapshot, "binding": summary["binding"]},
                                 Path(temp) / "evaluated.pt", folder / "checkpoint.pt")
                row.update(criterion=criterion, selection_value=metric)
                if state["best"] is None or metric < state["best"]["value"]:
                    state["best"] = {"stage": index + 1, "name": name, "epoch": epoch,
                                     "criterion": criterion, "value": metric, "model": snapshot,
                                     "dev": result, "scores": videos.to_dict("records")}
            state["history"].append(row)
            state["epoch"] = epoch
            print(json.dumps(row, allow_nan=False), flush=True)
            if evaluated or epoch % config["checkpoint_every"] == 0:
                capture(local)
        chosen = state["selections"][-1]
        atomic_csv(output / "dev_scores.csv", pd.DataFrame(chosen["scores"]))
        result = {"status": "complete", "summary": summary,
                  "selections": [{k: v for k, v in s.items() if k != "scores"} for s in state["selections"]],
                  "history": state["history"], "device": str(device)}
        result["environments"] = state["environments"]
        atomic_json(output / "result.json", result)
    print(f"PRNET_BRANCH_DEV_READY {output}", flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--device", choices=["cpu", "cuda"])
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    if args.execute and (args.output is None or args.device is None):
        parser.error("--execute requires --output and --device")
    if args.resume and not args.execute:
        parser.error("--resume requires --execute")
    result = run(json.loads(args.config.read_text(encoding="utf-8")), args.output,
                 device=args.device, execute=args.execute, resume=args.resume)
    if not args.execute:
        print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
