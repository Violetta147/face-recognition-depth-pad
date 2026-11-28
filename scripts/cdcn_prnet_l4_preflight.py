"""Preflight, allocator/1A check, equivalence audit, and L4 smoke test for Lab."""
from __future__ import annotations

import argparse
import copy
import json
import os
from pathlib import Path
import statistics
import subprocess
import sys
import time

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from torch.utils.checkpoint import checkpoint as activation_checkpoint

import cdcn_prnet_dev_schedule as schedule_module
from cdcn_prnet_dev_schedule import training_environment, write_json
import cdcn_prnet_expanded as expanded
from cdcn_prnet_locked_test import verify_run
from cdcn_prnet_smoke import sha
import cdcn_prnet_train_pilot as pilot_module
from cdcn_prnet_train_pilot import load_videos, read_recovery, sample_training_frame
from deepface_pad.losses import OfficialContrastiveDepthLoss
from deepface_pad.models.cdcn_official import OFFICIAL_CDCN_PROVENANCE, OfficialCDCN


def _checkpoint_bn_safe(module: nn.Module, x: torch.Tensor) -> torch.Tensor:
    """Checkpoint module forward without double-updating BatchNorm running stats."""
    bn_modules = [
        m for m in module.modules()
        if isinstance(m, nn.modules.batchnorm._BatchNorm) and m.track_running_stats
    ]
    saved_stats = [
        (
            m.running_mean.clone() if m.running_mean is not None else None,
            m.running_var.clone() if m.running_var is not None else None,
            m.num_batches_tracked.clone() if m.num_batches_tracked is not None else None,
        )
        for m in bn_modules
    ]
    calls = 0

    def _run(inp: torch.Tensor) -> torch.Tensor:
        nonlocal calls
        if calls > 0:
            for m, (mean, var, num) in zip(bn_modules, saved_stats):
                if mean is not None:
                    m.running_mean.copy_(mean)
                if var is not None:
                    m.running_var.copy_(var)
                if num is not None:
                    m.num_batches_tracked.copy_(num)
        calls += 1
        return module(inp)

    return activation_checkpoint(_run, x, use_reentrant=False)


class CheckpointedOfficialCDCN(OfficialCDCN):
    """OfficialCDCN subclass applying Option 1A activation checkpointing in Lab only."""

    def forward(self, image: torch.Tensor) -> dict[str, torch.Tensor]:
        if not self.training or not torch.is_grad_enabled():
            return super().forward(image)
        x = _checkpoint_bn_safe(self.conv1, image)
        x = _checkpoint_bn_safe(self.block1[0:3], x)
        x = _checkpoint_bn_safe(self.block1[3:6], x)
        first = _checkpoint_bn_safe(self.block1[6:10], x)
        second = _checkpoint_bn_safe(self.block2, first)
        third = _checkpoint_bn_safe(self.block3, second)
        fused = torch.cat(
            (
                self.resize_to_depth(first),
                self.resize_to_depth(second),
                self.resize_to_depth(third),
            ),
            dim=1,
        )
        depth = self.lastconv3(self.lastconv2(self.lastconv1(fused)))
        return {"depth": depth, "score": depth.mean(dim=(1, 2, 3))}


ALLOC_CONF = "expandable_segments:True,max_split_size_mb:128"
L4_REFERENCE_CU_PER_HOUR = (1.67, 2.00, 2.25)
DEFAULT_BUDGET_CU = 307.65


def alloc_env(base_env: dict[str, str] | None = None) -> dict[str, str]:
    env = dict(os.environ if base_env is None else base_env)
    env["PYTORCH_CUDA_ALLOC_CONF"] = ALLOC_CONF
    env["PYTORCH_ALLOC_CONF"] = ALLOC_CONF
    return env


def readonly_restore(
    data: Path,
    cache: Path,
    output: Path,
    prnet: Path,
    renderer: Path,
    *,
    splits: tuple[str, ...] = ("Train", "Dev"),
) -> None:
    """Restore Train/Dev assets strictly read-only from an existing Drive cache."""
    if not cache.is_dir():
        raise FileNotFoundError(f"Read-only source cache directory not found: {cache}")
    for split in splits:
        split_dir = cache / split
        if not split_dir.is_dir():
            raise FileNotFoundError(f"Read-only source split cache not found: {split_dir}")

    original_publish = expanded.publish_video
    original_mkdir = Path.mkdir

    def forbid_publish(*args, **kwargs):
        raise RuntimeError("Read-only cache guard: publish_video is forbidden")

    def guard_mkdir(self: Path, mode=0o777, parents=False, exist_ok=False):
        resolved_cache = cache.resolve()
        resolved_self = self.resolve()
        if resolved_self == resolved_cache or resolved_cache in resolved_self.parents:
            if not self.is_dir():
                raise RuntimeError(f"Read-only cache guard: refused to create {self}")
            return None
        return original_mkdir(self, mode=mode, parents=parents, exist_ok=exist_ok)

    expanded.publish_video = forbid_publish
    Path.mkdir = guard_mkdir
    try:
        expanded.prepare(
            data,
            cache,
            output,
            prnet,
            renderer,
            baseline=None,
            full=True,
            dev_cache=None,
            splits=splits,
            stage_dir=None,
            restore_only=True,
            workers=1,
        )
    finally:
        expanded.publish_video = original_publish
        Path.mkdir = original_mkdir


def check_equivalence(
    device: torch.device,
    *,
    batch: int = 4,
    steps: int = 2,
    seed: int = 43,
    tol: float | None = None,
) -> dict[str, object]:
    """Verify exact training equivalence between standard OfficialCDCN and Option 1A."""
    if tol is None:
        tol = 1e-6 if device.type == "cuda" else 1e-7
    torch.manual_seed(seed)
    ref = OfficialCDCN(theta=0.7).to(device).train()
    ckpt = CheckpointedOfficialCDCN(theta=0.7).to(device).train()
    if list(ref.state_dict().keys()) != list(ckpt.state_dict().keys()):
        raise AssertionError("state_dict keys differ between standard and 1A OfficialCDCN")
    ckpt.load_state_dict(copy.deepcopy(ref.state_dict()))

    opt_ref = torch.optim.Adam(ref.parameters(), lr=1e-4, weight_decay=5e-5)
    opt_ckpt = torch.optim.Adam(ckpt.parameters(), lr=1e-4, weight_decay=5e-5)
    contrast = OfficialContrastiveDepthLoss().to(device)
    gen = torch.Generator(device="cpu").manual_seed(seed + 100)

    max_depth_diff = 0.0
    max_loss_diff = 0.0
    max_grad_diff = 0.0
    max_bn_stat_diff = 0.0
    max_weight_diff = 0.0
    bn_count = 0

    for _ in range(steps):
        image = torch.randn(batch, 3, 256, 256, generator=gen).to(device)
        target = torch.rand(batch, 1, 32, 32, generator=gen).to(device)
        if image.requires_grad:
            raise AssertionError("Input image must have requires_grad=False")

        opt_ref.zero_grad(set_to_none=True)
        opt_ckpt.zero_grad(set_to_none=True)

        out_ref = ref(image)["depth"]
        out_ckpt = ckpt(image)["depth"]
        max_depth_diff = max(max_depth_diff, float((out_ref - out_ckpt).abs().max().item()))

        loss_ref = F.mse_loss(out_ref, target) + contrast(out_ref, target)
        loss_ckpt = F.mse_loss(out_ckpt, target) + contrast(out_ckpt, target)
        max_loss_diff = max(max_loss_diff, float((loss_ref - loss_ckpt).abs().item()))

        loss_ref.backward()
        loss_ckpt.backward()

        for (name_r, p_r), (name_c, p_c) in zip(ref.named_parameters(), ckpt.named_parameters(), strict=True):
            if name_r != name_c or p_r.grad is None or p_c.grad is None:
                raise AssertionError(f"Missing or mismatched gradient for {name_r}")
            max_grad_diff = max(max_grad_diff, float((p_r.grad - p_c.grad).abs().max().item()))

        opt_ref.step()
        opt_ckpt.step()

        bn_pairs = [
            (m_r, m_c)
            for m_r, m_c in zip(ref.modules(), ckpt.modules(), strict=True)
            if isinstance(m_r, nn.modules.batchnorm._BatchNorm)
        ]
        bn_count = len(bn_pairs)
        for m_r, m_c in bn_pairs:
            if not torch.equal(m_r.num_batches_tracked, m_c.num_batches_tracked):
                raise AssertionError("BatchNorm num_batches_tracked diverged (double update suspected)")
            max_bn_stat_diff = max(
                max_bn_stat_diff,
                float((m_r.running_mean - m_c.running_mean).abs().max().item()),
                float((m_r.running_var - m_c.running_var).abs().max().item()),
            )
        for key, t_r in ref.state_dict().items():
            t_c = ckpt.state_dict()[key]
            if t_r.is_floating_point():
                max_weight_diff = max(max_weight_diff, float((t_r - t_c).abs().max().item()))
            elif not torch.equal(t_r, t_c):
                raise AssertionError(f"Integer buffer mismatch for {key}")

    worst = max(max_depth_diff, max_loss_diff, max_grad_diff, max_bn_stat_diff, max_weight_diff)
    if worst > tol:
        raise AssertionError(f"1A equivalence exceeded tolerance {tol}: max_diff={worst}")

    return {
        "status": "ok",
        "device": str(device),
        "batch": batch,
        "steps": steps,
        "tolerance": tol,
        "batchnorm_layers": bn_count,
        "max_depth_diff": max_depth_diff,
        "max_loss_diff": max_loss_diff,
        "max_grad_diff": max_grad_diff,
        "max_bn_stat_diff": max_bn_stat_diff,
        "max_weight_diff": max_weight_diff,
    }


def step_probe(
    initial: Path,
    assets: Path,
    protocol: Path,
    device: torch.device,
    *,
    steps: int = 3,
    workers: int = 4,
    activation_checkpointing: bool = False,
) -> dict[str, object]:
    """Probe a few FP32 batch-56 training steps from the epoch-100 resume checkpoint."""
    locked = verify_run(initial, protocol)
    splits = load_videos(assets, "full", protocol)
    batch_size = locked["batch"]
    seed = locked["seed"]
    config = {
        "profile": "full",
        "seed": seed,
        "batch": batch_size,
        "workers": workers,
        "device": device.type,
        "assets_manifest_sha256": sha(assets / "smoke_summary.json"),
        "architecture_source_commit": OFFICIAL_CDCN_PROVENANCE["git_commit"],
    }
    if config["assets_manifest_sha256"] != locked["assets_manifest_sha256"]:
        raise ValueError("Restore the original Train/Dev manifest before probing")

    saved = read_recovery(initial / "resume.pt", config)
    rng = np.random.default_rng(seed)
    rng.bit_generator.state = saved["numpy_rng"]
    train_videos = sorted(splits["Train"])
    shuffled = rng.permutation(train_videos)

    model = (
        CheckpointedOfficialCDCN(theta=0.7)
        if activation_checkpointing
        else OfficialCDCN(theta=0.7)
    ).to(device).train()
    model.load_state_dict(saved["model"])
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-4, weight_decay=5e-5)
    optimizer.load_state_dict(saved["optimizer"])
    contrast = OfficialContrastiveDepthLoss().to(device)

    preloaded = []
    for step_idx in range(steps):
        videos = shuffled[step_idx * batch_size : (step_idx + 1) * batch_size]
        samples = [sample_training_frame(assets, splits["Train"][v], rng) for v in videos]
        imgs, tgts = zip(*samples)
        preloaded.append((torch.stack(imgs), torch.stack(tgts)))

    gpu = device.type == "cuda"
    if gpu:
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats(device)

    step_seconds = []
    try:
        for imgs, tgts in preloaded:
            t0 = time.perf_counter()
            optimizer.zero_grad(set_to_none=True)
            prediction = model(imgs.to(device))["depth"]
            loss = F.mse_loss(prediction, tgts.to(device)) + contrast(prediction, tgts.to(device))
            if not torch.isfinite(loss).item():
                raise ValueError("Non-finite loss during step-probe")
            loss.backward()
            optimizer.step()
            if gpu:
                torch.cuda.synchronize(device)
            step_seconds.append(time.perf_counter() - t0)
    except torch.cuda.OutOfMemoryError as exc:
        return {
            "status": "out_of_memory",
            "activation_checkpointing": bool(activation_checkpointing),
            "batch": batch_size,
            "steps": steps,
            "error": str(exc),
        }

    return {
        "status": "ok",
        "activation_checkpointing": bool(activation_checkpointing),
        "batch": batch_size,
        "steps": steps,
        "environment": training_environment(device),
        "peak_allocated_bytes": torch.cuda.max_memory_allocated(device) if gpu else None,
        "peak_reserved_bytes": torch.cuda.max_memory_reserved(device) if gpu else None,
        "step_seconds": step_seconds,
        "median_step_seconds": statistics.median(step_seconds),
    }


def estimate_budget(
    smoke_report: dict[str, object],
    *,
    start_epoch: int,
    target_epochs: int,
    dev_every: int,
    cu_per_hour: float | None,
    budget_cu: float,
) -> dict[str, object]:
    """Estimate remaining runtime, CU cost, and Colab session count from smoke measurements."""
    epoch_rows = smoke_report["history"][smoke_report.get("resumed_from_epoch", start_epoch) :]
    if not epoch_rows:
        raise ValueError("Smoke report contains no newly trained epochs")
    steady_epoch_seconds = (
        statistics.median(row["seconds"] for row in epoch_rows[1:])
        if len(epoch_rows) > 1
        else float(epoch_rows[0]["seconds"])
    )
    dev_seconds = float(smoke_report["dev_seconds"])
    remaining_epochs = target_epochs - start_epoch
    milestones = list(range(start_epoch + dev_every, target_epochs, dev_every)) + [target_epochs]
    remaining_dev_evals = len(milestones)

    pure_hours = (remaining_epochs * steady_epoch_seconds + remaining_dev_evals * dev_seconds) / 3600.0
    buffered_hours = pure_hours * 1.15

    rates = list(L4_REFERENCE_CU_PER_HOUR)
    if cu_per_hour is not None and cu_per_hour not in rates:
        rates.insert(0, float(cu_per_hour))

    cu_estimates = {}
    for rate in rates:
        key = f"{rate:.2f}_cu_per_hour"
        cu_pure = pure_hours * rate
        cu_buf = buffered_hours * rate
        cu_estimates[key] = {
            "cu_per_hour": rate,
            "pure_compute_cu": round(cu_pure, 2),
            "buffered_15pct_cu": round(cu_buf, 2),
            "remaining_after_buffered_cu": round(budget_cu - cu_buf, 2),
            "fits_budget": cu_buf <= budget_cu,
        }

    return {
        "start_epoch": start_epoch,
        "target_epochs": target_epochs,
        "remaining_epochs": remaining_epochs,
        "remaining_dev_evals": remaining_dev_evals,
        "first_smoke_epoch_seconds": float(epoch_rows[0]["seconds"]),
        "steady_epoch_seconds": steady_epoch_seconds,
        "dev_eval_seconds": dev_seconds,
        "pure_compute_hours": round(pure_hours, 3),
        "buffered_hours_15pct": round(buffered_hours, 3),
        "recommended_colab_sessions_8h": max(1, int(-(-buffered_hours // 8.0))),
        "budget_cu": budget_cu,
        "cu_estimates": cu_estimates,
    }


def _run_subcommand(args: list[str], env: dict[str, str]) -> subprocess.CompletedProcess:
    return subprocess.run(args, env=env, check=True)


def orchestrate(
    initial: Path,
    assets: Path,
    protocol: Path,
    smoke_root: Path,
    *,
    smoke_epochs: int = 2,
    workers: int = 4,
    cu_per_hour: float | None = None,
    budget_cu: float = DEFAULT_BUDGET_CU,
    target_epochs: int = 1300,
    dev_every: int = 50,
    device: str = "cuda",
) -> dict[str, object]:
    """Run Q1 allocator probe -> optional 1A equivalence + probe -> Q4 smoke train."""
    locked = verify_run(initial, protocol)
    start_epoch = locked["epoch"]
    run_dir = smoke_root / str(time.time_ns())
    run_dir.mkdir(parents=True, exist_ok=True)
    env = alloc_env()
    self_script = Path(__file__).resolve()

    phase1_path = run_dir / "phase1_allocator_probe.json"
    _run_subcommand(
        [
            sys.executable, "-u", str(self_script), "step-probe",
            "--initial", str(initial), "--assets", str(assets), "--protocol", str(protocol),
            "--workers", str(workers), "--device", device, "--output", str(phase1_path),
        ],
        env,
    )
    phase1 = json.loads(phase1_path.read_text(encoding="utf-8"))

    equiv_report = None
    phase2 = None
    if phase1["status"] == "ok":
        selected_mode = "standard_allocator_tuned"
        use_ckpt = False
    elif phase1["status"] == "out_of_memory":
        equiv_path = run_dir / "phase2_equivalence.json"
        _run_subcommand(
            [
                sys.executable, "-u", str(self_script), "equivalence",
                "--device", device, "--output", str(equiv_path),
            ],
            env,
        )
        equiv_report = json.loads(equiv_path.read_text(encoding="utf-8"))

        phase2_path = run_dir / "phase2_1a_probe.json"
        _run_subcommand(
            [
                sys.executable, "-u", str(self_script), "step-probe",
                "--initial", str(initial), "--assets", str(assets), "--protocol", str(protocol),
                "--workers", str(workers), "--device", device,
                "--activation-checkpointing", "--output", str(phase2_path),
            ],
            env,
        )
        phase2 = json.loads(phase2_path.read_text(encoding="utf-8"))
        if phase2["status"] != "ok":
            raise RuntimeError(f"Option 1A step-probe did not succeed: {phase2}")
        selected_mode = "activation_checkpointing_1a"
        use_ckpt = True
    else:
        raise RuntimeError(f"Unexpected phase1 status: {phase1}")

    smoke_train_dir = run_dir / f"smoke-train-{start_epoch + smoke_epochs}"
    cmd = [
        sys.executable, "-u", str(self_script), "train-pilot",
        "--assets", str(assets), "--output", str(smoke_train_dir),
        "--epochs", str(start_epoch + smoke_epochs),
        "--batch", str(locked["batch"]), "--seed", str(locked["seed"]),
        "--device", device, "--profile", "full", "--protocol", str(protocol),
        "--workers", str(workers), "--checkpoint-every", "1",
        "--resume", str(initial / "resume.pt"),
    ]
    if use_ckpt:
        cmd.append("--activation-checkpointing")
    _run_subcommand(cmd, env)

    smoke_report = json.loads((smoke_train_dir / "pilot_result.json").read_text(encoding="utf-8"))
    budget_summary = estimate_budget(
        smoke_report,
        start_epoch=start_epoch,
        target_epochs=target_epochs,
        dev_every=dev_every,
        cu_per_hour=cu_per_hour,
        budget_cu=budget_cu,
    )
    alloc_bytes = smoke_report.get("peak_train_gpu_allocated_bytes")
    res_bytes = smoke_report.get("peak_train_gpu_reserved_bytes")

    summary = {
        "selected_mode": selected_mode,
        "activation_checkpointing": use_ckpt,
        "alloc_conf": ALLOC_CONF,
        "phase1_probe": phase1,
        "phase2_equivalence": equiv_report,
        "phase2_1a_probe": phase2,
        "smoke_train_dir": str(smoke_train_dir),
        "smoke_gpu": smoke_report.get("gpu"),
        "smoke_peak_allocated_bytes": alloc_bytes,
        "smoke_peak_allocated_gib": round(alloc_bytes / 2**30, 3) if alloc_bytes is not None else None,
        "smoke_peak_reserved_bytes": res_bytes,
        "smoke_peak_reserved_gib": round(res_bytes / 2**30, 3) if res_bytes is not None else None,
        "smoke_dev": smoke_report.get("dev"),
        "budget_estimate": budget_summary,
    }
    verified_mode = {
        "selected_mode": selected_mode,
        "activation_checkpointing": use_ckpt,
        "alloc_conf": ALLOC_CONF,
        "verified_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "smoke_summary_path": str(run_dir / "l4_smoke_summary.json"),
        "smoke_gpu": smoke_report.get("gpu"),
        "smoke_peak_allocated_gib": summary["smoke_peak_allocated_gib"],
        "smoke_peak_reserved_gib": summary["smoke_peak_reserved_gib"],
    }
    write_json(run_dir / "l4_smoke_summary.json", summary)
    write_json(smoke_root / "latest_verified_mode.json", verified_mode)
    print(json.dumps(summary, indent=2), flush=True)
    print(f"L4_SMOKE_PASS {smoke_root / 'latest_verified_mode.json'}", flush=True)
    return summary


def run_train_pilot(
    assets: Path,
    output: Path,
    device: torch.device,
    epochs: int,
    batch: int,
    seed: int,
    profile: str = "pilot",
    protocol: Path | None = None,
    workers: int = 1,
    *,
    checkpoint_every: int = 0,
    resume: Path | None = None,
    activation_checkpointing: bool = False,
) -> None:
    """Run pilot.train with optional Option 1A wrapper and reserved-VRAM logging."""
    orig_cdcn = pilot_module.OfficialCDCN
    if activation_checkpointing:
        pilot_module.OfficialCDCN = CheckpointedOfficialCDCN
    try:
        pilot_module.train(
            assets,
            output,
            device,
            epochs,
            batch,
            seed,
            profile,
            protocol,
            workers,
            checkpoint_every=checkpoint_every,
            resume=resume,
        )
    finally:
        pilot_module.OfficialCDCN = orig_cdcn

    report_path = output / "pilot_result.json"
    if report_path.is_file():
        report = json.loads(report_path.read_text(encoding="utf-8"))
        report["activation_checkpointing"] = bool(activation_checkpointing)
        report["peak_train_gpu_reserved_bytes"] = (
            torch.cuda.max_memory_reserved(device) if device.type == "cuda" else None
        )
        write_json(report_path, report)


def run_continue_schedule(
    initial: Path,
    assets: Path,
    protocol: Path,
    output: Path,
    device: torch.device,
    *,
    epochs: int = 1300,
    dev_every: int = 50,
    checkpoint_every: int = 5,
    workers: int = 4,
    activation_checkpointing: bool = False,
) -> None:
    """Run continue_training with isolated Lab Option 1A runtime and allocator metadata."""
    orig_cdcn = pilot_module.OfficialCDCN
    orig_env_fn = schedule_module.training_environment

    def _lab_training_environment(target_device: torch.device) -> dict[str, object]:
        env_info = orig_env_fn(target_device)
        env_info["activation_checkpointing"] = bool(activation_checkpointing)
        env_info["pytorch_cuda_alloc_conf"] = os.environ.get("PYTORCH_CUDA_ALLOC_CONF")
        env_info["pytorch_alloc_conf"] = os.environ.get("PYTORCH_ALLOC_CONF")
        return env_info

    if activation_checkpointing:
        pilot_module.OfficialCDCN = CheckpointedOfficialCDCN
    schedule_module.training_environment = _lab_training_environment
    try:
        schedule_module.continue_training(
            initial,
            assets,
            protocol,
            output,
            device,
            epochs=epochs,
            dev_every=dev_every,
            checkpoint_every=checkpoint_every,
            workers=workers,
        )
    finally:
        pilot_module.OfficialCDCN = orig_cdcn
        schedule_module.training_environment = orig_env_fn


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_rest = sub.add_parser("readonly-restore")
    for name in ("data", "cache", "output", "prnet", "renderer"):
        p_rest.add_argument(f"--{name}", type=Path, required=True)
    p_rest.add_argument("--splits", nargs="+", choices=("Train", "Dev"), default=("Train", "Dev"))

    p_eq = sub.add_parser("equivalence")
    p_eq.add_argument("--device", choices=("cuda", "cpu"), default="cuda")
    p_eq.add_argument("--batch", type=int, default=4)
    p_eq.add_argument("--steps", type=int, default=2)
    p_eq.add_argument("--seed", type=int, default=43)
    p_eq.add_argument("--output", type=Path)

    p_probe = sub.add_parser("step-probe")
    for name in ("initial", "assets", "protocol", "output"):
        p_probe.add_argument(f"--{name}", type=Path, required=True)
    p_probe.add_argument("--steps", type=int, default=3)
    p_probe.add_argument("--workers", type=int, default=4)
    p_probe.add_argument("--device", choices=("cuda", "cpu"), default="cuda")
    p_probe.add_argument("--activation-checkpointing", action="store_true")

    p_orch = sub.add_parser("orchestrate")
    for name in ("initial", "assets", "protocol", "smoke-root"):
        p_orch.add_argument(f"--{name}", type=Path, required=True)
    p_orch.add_argument("--smoke-epochs", type=int, default=2)
    p_orch.add_argument("--workers", type=int, default=4)
    p_orch.add_argument("--cu-per-hour", type=float)
    p_orch.add_argument("--budget-cu", type=float, default=DEFAULT_BUDGET_CU)
    p_orch.add_argument("--target-epochs", type=int, default=1300)
    p_orch.add_argument("--dev-every", type=int, default=50)
    p_orch.add_argument("--device", choices=("cuda", "cpu"), default="cuda")

    p_train = sub.add_parser("train-pilot")
    p_train.add_argument("--assets", type=Path, required=True)
    p_train.add_argument("--output", type=Path, required=True)
    p_train.add_argument("--epochs", type=int, default=3)
    p_train.add_argument("--batch", type=int, default=3)
    p_train.add_argument("--seed", type=int, default=43)
    p_train.add_argument("--device", choices=("cuda", "cpu"), default="cuda")
    p_train.add_argument("--profile", choices=("pilot", "expanded", "full"), default="pilot")
    p_train.add_argument("--protocol", type=Path)
    p_train.add_argument("--workers", type=int, default=1)
    p_train.add_argument("--checkpoint-every", type=int, default=0)
    p_train.add_argument("--resume", type=Path)
    p_train.add_argument("--activation-checkpointing", action="store_true")

    p_sched = sub.add_parser("continue-schedule")
    for name in ("initial", "assets", "protocol", "output"):
        p_sched.add_argument(f"--{name}", type=Path, required=True)
    p_sched.add_argument("--epochs", type=int, default=1300)
    p_sched.add_argument("--dev-every", type=int, default=50)
    p_sched.add_argument("--checkpoint-every", type=int, default=5)
    p_sched.add_argument("--workers", type=int, default=4)
    p_sched.add_argument("--device", choices=("cuda", "cpu"), default="cuda")
    p_sched.add_argument("--activation-checkpointing", action="store_true")

    args = parser.parse_args()
    if args.command == "readonly-restore":
        readonly_restore(args.data, args.cache, args.output, args.prnet, args.renderer, splits=tuple(args.splits))
    elif args.command == "equivalence":
        if args.device == "cuda" and not torch.cuda.is_available():
            parser.error("CUDA requested for equivalence check but not available")
        report = check_equivalence(torch.device(args.device), batch=args.batch, steps=args.steps, seed=args.seed)
        if args.output:
            write_json(args.output, report)
        print(json.dumps(report, indent=2), flush=True)
    elif args.command == "step-probe":
        if args.device == "cuda" and not torch.cuda.is_available():
            parser.error("CUDA requested for step-probe but not available")
        report = step_probe(
            args.initial, args.assets, args.protocol, torch.device(args.device),
            steps=args.steps, workers=args.workers, activation_checkpointing=args.activation_checkpointing,
        )
        write_json(args.output, report)
        print(json.dumps(report, indent=2), flush=True)
    elif args.command == "orchestrate":
        if args.device == "cuda" and not torch.cuda.is_available():
            parser.error("CUDA requested for orchestrate but not available")
        orchestrate(
            args.initial, args.assets, args.protocol, args.smoke_root,
            smoke_epochs=args.smoke_epochs, workers=args.workers, cu_per_hour=args.cu_per_hour,
            budget_cu=args.budget_cu, target_epochs=args.target_epochs, dev_every=args.dev_every,
            device=args.device,
        )
    elif args.command == "train-pilot":
        if args.device == "cuda" and not torch.cuda.is_available():
            parser.error("CUDA requested for train-pilot but not available")
        run_train_pilot(
            args.assets, args.output, torch.device(args.device), args.epochs, args.batch, args.seed,
            args.profile, args.protocol, args.workers,
            checkpoint_every=args.checkpoint_every, resume=args.resume,
            activation_checkpointing=args.activation_checkpointing,
        )
    elif args.command == "continue-schedule":
        if args.device == "cuda" and not torch.cuda.is_available():
            parser.error("CUDA requested for continue-schedule but not available")
        run_continue_schedule(
            args.initial, args.assets, args.protocol, args.output, torch.device(args.device),
            epochs=args.epochs, dev_every=args.dev_every, checkpoint_every=args.checkpoint_every,
            workers=args.workers, activation_checkpointing=args.activation_checkpointing,
        )


if __name__ == "__main__":
    main()
