"""Synthetic implementation checks only; these are not OULU experiment results."""
import copy
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys

import numpy as np
import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import cdcn_prnet_branches as branches
from test_cdcn_prnet_train_pilot import make_assets


class TinyHead(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.backbone = torch.nn.Linear(3, 1)
        self.head = torch.nn.Linear(1, 1)

    def train(self, mode=True):
        super().train(mode)
        if not any(p.requires_grad for p in self.backbone.parameters()):
            self.backbone.eval()
        return self

    def forward(self, image):
        value = torch.sigmoid(self.backbone(image.mean((2, 3))))
        depth = value[:, :, None, None].expand(-1, 1, 32, 32)
        return {"depth": depth, "logit": self.head(value).flatten()}


@pytest.fixture
def case(tmp_path, monkeypatch):
    assets = tmp_path / "assets"
    make_assets(assets)
    torch.manual_seed(91)
    initial = tmp_path / "initial.pt"
    torch.save({"model": TinyHead().state_dict()}, initial)
    monkeypatch.setattr(branches, "build_model", lambda kind: TinyHead())
    stage = {"name": "joint", "epochs": 2, "lr": 0.01, "weight_decay": 0.0,
             "scheduler": {"step_size": 1, "gamma": 0.5}}
    config = {"profile": "pilot", "assets": str(assets), "protocol": None,
              "initial_checkpoint": str(initial), "initial_checkpoint_sha256": branches.sha(initial),
              "model": "head", "seed": 43, "batch": 2, "workers": 1,
              "dev_every": 1, "checkpoint_every": 1,
              "loss": {"implementation": "official_cdcn", "classification": "bce",
                       "lambda_abs": 1.0, "lambda_contrast": 1.0, "lambda_cls": 1.0},
              "stages": [dict(stage, name=name) for name in ("depth", "head", "joint")]}
    return config, tmp_path


def recovery(path):
    return torch.load(path / "recovery.pt", map_location="cpu", weights_only=True)


def test_preflight_never_creates_output(case):
    config, root = case
    target = root / "not-created"
    result = branches.run(config, target, device=None)
    assert not target.exists()
    assert result["optimizer_updates"] == 12
    assert result["scope"] == "pilot"
    assert len(result["binding"]["assets_content_sha256"]) == 64


@pytest.mark.parametrize("field", ["epochs", "lr", "weight_decay", "scheduler"])
def test_stage_budget_and_policy_are_explicit(case, field):
    config, _ = case
    del config["stages"][0][field]
    with pytest.raises(ValueError):
        branches.validate_config(config)


def test_dev_targets_and_video_mean_use_prnet_loader(case, monkeypatch):
    config, _ = case
    splits, _ = branches.preflight(config)
    seen = []
    real_loss = branches._loss

    def inspect(cfg, output, batch, stage):
        for label, target in zip(batch["label"], batch["depth"]):
            assert torch.allclose(target, torch.full_like(target, 100 / 255) if label == 1 else torch.zeros_like(target))
        seen.extend(batch["label"].tolist())
        return real_loss(cfg, output, batch, stage)

    monkeypatch.setattr(branches, "_loss", inspect)
    frames, videos, result = branches.evaluate_dev(TinyHead(), Path(config["assets"]), splits["Dev"], config, "joint", torch.device("cpu"))
    assert len(frames) == 24 and len(videos) == 3 and len(seen) == 24
    for row in videos.itertuples():
        assert row.score == pytest.approx(frames.loc[frames.video_id.eq(row.video_id), "score"].mean())
    metrics = result["metrics"]
    assert metrics["acer"] == (max(metrics["apcer_print"], metrics["apcer_replay"]) + metrics["bpcer"]) / 2


def test_parallel_batch_loader_matches_original_sampling(case):
    config, _ = case
    videos = branches.preflight(config)[0]["Train"]
    root = Path(config["assets"])
    rng = np.random.default_rng(43)
    with ThreadPoolExecutor(max_workers=2) as pool:
        actual = list(branches.training_batches(root, videos, rng, 2, 2, pool))
    reference_rng = np.random.default_rng(43)
    names = reference_rng.permutation(sorted(videos))
    expected = []
    for start in range(0, len(names), 2):
        group = names[start:start + 2]
        seeds = reference_rng.integers(0, 2**63, size=len(group))
        samples = [branches.sample_training_frame(root, videos[n], np.random.default_rng(s)) for n, s in zip(group, seeds)]
        expected.append(tuple(torch.stack(part) for part in zip(*samples)))
    for (images, targets, _), (rgb, depth) in zip(actual, expected):
        assert torch.equal(images, rgb) and torch.equal(targets, depth)


@pytest.mark.parametrize("stop", [(0, 1), (0, 2), (1, 0), (1, 1), (2, 0)])
def test_recovery_matches_uninterrupted_training_across_stage_boundaries(case, monkeypatch, stop):
    config, root = case
    continuous = root / "continuous"
    expected = branches.run(config, continuous, device="cpu", execute=True)
    original = branches.save_state

    def interrupt(state, local, output):
        original(state, local, output)
        if (state["stage_index"], state["epoch"]) == stop:
            raise InterruptedError("synthetic interruption")

    monkeypatch.setattr(branches, "save_state", interrupt)
    resumed = root / "resumed"
    with pytest.raises(InterruptedError):
        branches.run(config, resumed, device="cpu", execute=True)
    saved = recovery(resumed)
    assert saved["optimizer"]["state"] or saved["epoch"] == 0
    monkeypatch.setattr(branches, "save_state", original)
    actual = branches.run(config, resumed, device="cpu", execute=True, resume=True)
    assert actual["history"] == expected["history"]
    assert actual["selections"] == expected["selections"]
    a, b = recovery(continuous), recovery(resumed)
    assert all(torch.equal(v, b["model"][k]) for k, v in a["model"].items())
    assert a["numpy_rng"] == b["numpy_rng"]
    assert torch.equal(a["torch_rng"], b["torch_rng"])
    assert len(actual["environments"]) == 2


def test_recovery_rejects_changed_inputs_and_plan(case, monkeypatch):
    config, root = case
    run = root / "run"
    branches.run(config, run, device="cpu", execute=True)
    modified = copy.deepcopy(config)
    modified["stages"][0]["lr"] *= 2
    with pytest.raises(ValueError, match="unchanged plan"):
        branches.run(modified, run, device="cpu", execute=True, resume=True)
    image = next(Path(config["assets"]).rglob("*_scene.jpg"))
    image.write_bytes(image.read_bytes() + b"changed")
    with pytest.raises(ValueError, match="unchanged plan"):
        branches.run(config, run, device="cpu", execute=True, resume=True)


def test_head_only_preserves_backbone(case):
    config, root = case
    config["stages"] = [config["stages"][1]]
    config["loss"].update(lambda_abs=0.0, lambda_contrast=0.0)
    initial = torch.load(config["initial_checkpoint"], weights_only=True)["model"]
    target = root / "frozen"
    branches.run(config, target, device="cpu", execute=True)
    weights = recovery(target)["model"]
    assert all(torch.equal(v, weights[k]) for k, v in initial.items() if k.startswith("backbone."))
    assert any(not torch.equal(v, weights[k]) for k, v in initial.items() if k.startswith("head."))
    # Identical image distributions across labels tie on ACER. The first epoch
    # must win, and final weights must be restored from it rather than the last.
    assert recovery(target)["selections"][0]["epoch"] == 1
    first = torch.load(target / "stage-01-head/epoch-0001/checkpoint.pt", weights_only=True)["model"]
    last = torch.load(target / "stage-01-head/epoch-0002/checkpoint.pt", weights_only=True)["model"]
    assert all(torch.equal(v, weights[k]) for k, v in first.items())
    assert any(not torch.equal(v, weights[k]) for k, v in last.items())


def test_staged_focal_uses_pad_selection_after_depth_warmup(case):
    config, root = case
    config["loss"].update(classification="focal", alpha=0.25, gamma=2.0)
    result = branches.run(config, root / "focal", device="cpu", execute=True)
    assert [s["criterion"] for s in result["selections"]] == ["depth_loss", "dev_acer", "dev_acer"]
    assert [s["dev"]["scorer"] for s in result["selections"]] == ["depth_mean", "head", "head"]


def test_failed_publish_retains_local_recovery(case, monkeypatch):
    config, root = case
    locals_written = []

    def drive_failure(state, local, destination):
        local.parent.mkdir(parents=True, exist_ok=True)
        torch.save(state, local)
        locals_written.append(local)
        raise OSError("synthetic Drive failure")

    monkeypatch.setattr(branches, "publish_recovery", drive_failure)
    with pytest.raises(OSError, match="synthetic Drive failure"):
        branches.run(config, root / "failed-publish", device="cpu", execute=True)
    assert locals_written[0].exists()
    saved = torch.load(locals_written[0], map_location="cpu", weights_only=True)
    assert saved["epoch"] == 0 and saved["model"]


def test_disallows_test_selection_in_plan(case):
    config, _ = case
    config["eval_split"] = "Test"
    with pytest.raises(ValueError, match="config keys differ"):
        branches.preflight(config)


def test_checkpoint_publish_announces_progress(tmp_path, monkeypatch, capsys):
    def save(state, local, destination):
        torch.save(state, destination)

    monkeypatch.setattr(branches, "publish_recovery", save)
    branches.write_checkpoint({"value": torch.tensor(1)}, tmp_path / "local.pt", tmp_path / "recovery.pt")
    output = capsys.readouterr().out
    assert "Save PRNet recovery.pt" in output
    assert "started" in output and "finished" in output and "elapsed" in output


def test_cli_help_is_read_only():
    import subprocess
    result = subprocess.run([sys.executable, str(Path(branches.__file__)), "--help"], capture_output=True, text=True)
    assert result.returncode == 0
    assert "--execute" in result.stdout and "--resume" in result.stdout
