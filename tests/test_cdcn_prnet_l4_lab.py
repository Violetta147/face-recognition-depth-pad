import ast
import base64
import gzip
import io
import json
from pathlib import Path
import sys
import tarfile

import pytest
import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import cdcn_prnet_l4_preflight as preflight
import cdcn_prnet_expanded as expanded
sys.path.pop(0)


def test_option_1a_activation_checkpointing_matches_standard_cdcn():
    report = preflight.check_equivalence(torch.device("cpu"), batch=2, steps=2, seed=43, tol=1e-7)
    assert report["status"] == "ok"
    assert report["batchnorm_layers"] == 12
    assert max(
        report["max_depth_diff"],
        report["max_loss_diff"],
        report["max_grad_diff"],
        report["max_bn_stat_diff"],
        report["max_weight_diff"],
    ) <= 1e-7


def test_readonly_restore_blocks_cache_creation_and_publish(tmp_path, monkeypatch):
    data, cache, out, prnet, renderer = (tmp_path / n for n in ("data", "cache", "out", "prnet", "renderer"))
    data.mkdir()
    with pytest.raises(FileNotFoundError, match="Read-only source cache"):
        preflight.readonly_restore(data, cache, out, prnet, renderer)

    for split in ("Train", "Dev"):
        (cache / split).mkdir(parents=True)

    called = {}

    def fake_prepare(*args, **kwargs):
        called["restore_only"] = kwargs["restore_only"]
        called["dev_cache"] = kwargs["dev_cache"]
        called["baseline"] = kwargs["baseline"]
        with pytest.raises(RuntimeError, match="publish_video is forbidden"):
            expanded.publish_video()
        with pytest.raises(RuntimeError, match="refused to create"):
            (cache / "Train" / "new_subdir").mkdir()
        (cache / "Train").mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(expanded, "prepare", fake_prepare)
    preflight.readonly_restore(data, cache, out, prnet, renderer)
    assert called == {"restore_only": True, "dev_cache": None, "baseline": None}


def test_orchestrate_falls_back_to_1a_on_oom_and_records_mode(tmp_path, monkeypatch):
    initial, assets, protocol, smoke_root = (tmp_path / n for n in ("initial", "assets", "protocol.tar", "smoke"))
    initial.mkdir()
    (initial / "resume.pt").write_bytes(b"stub")
    assets.mkdir()
    protocol.write_bytes(b"proto")
    monkeypatch.setattr(preflight, "verify_run", lambda *args: {"epoch": 100, "batch": 56, "seed": 43})

    calls = []

    def fake_run(cmd, env):
        assert env["PYTORCH_CUDA_ALLOC_CONF"] == preflight.ALLOC_CONF
        calls.append(cmd)
        if "step-probe" in cmd:
            out = Path(cmd[cmd.index("--output") + 1])
            is_1a = "--activation-checkpointing" in cmd
            payload = (
                {"status": "ok", "activation_checkpointing": True, "peak_allocated_bytes": 6 * 2**30}
                if is_1a
                else {"status": "out_of_memory", "activation_checkpointing": False}
            )
            out.write_text(json.dumps(payload), encoding="utf-8")
        elif "equivalence" in cmd:
            out = Path(cmd[cmd.index("--output") + 1])
            out.write_text(json.dumps({"status": "ok", "max_weight_diff": 0.0}), encoding="utf-8")
        elif "train-pilot" in cmd:
            assert cmd[2].endswith("cdcn_prnet_l4_preflight.py")
            assert "--activation-checkpointing" in cmd
            out = Path(cmd[cmd.index("--output") + 1])
            out.mkdir(parents=True, exist_ok=True)
            report = {
                "gpu": "NVIDIA L4",
                "resumed_from_epoch": 100,
                "history": [{"epoch": i, "seconds": 35.0 if i <= 101 else 32.0} for i in range(1, 103)],
                "dev_seconds": 180.0,
                "peak_train_gpu_allocated_bytes": int(6.5 * 2**30),
                "peak_train_gpu_reserved_bytes": int(8.2 * 2**30),
                "dev": {"acer_pooled": 0.0104, "threshold_from_dev": 0.0007},
            }
            (out / "pilot_result.json").write_text(json.dumps(report), encoding="utf-8")

    monkeypatch.setattr(preflight, "_run_subcommand", fake_run)
    summary = preflight.orchestrate(initial, assets, protocol, smoke_root, cu_per_hour=1.67, device="cpu")
    assert summary["selected_mode"] == "activation_checkpointing_1a"
    assert summary["activation_checkpointing"] is True
    assert len(calls) == 4
    verified = json.loads((smoke_root / "latest_verified_mode.json").read_text(encoding="utf-8"))
    assert verified["activation_checkpointing"] is True
    assert summary["budget_estimate"]["remaining_epochs"] == 1200
    assert "1.67_cu_per_hour" in summary["budget_estimate"]["cu_estimates"]


def test_orchestrate_uses_standard_mode_when_allocator_probe_passes(tmp_path, monkeypatch):
    initial, assets, protocol, smoke_root = (tmp_path / n for n in ("initial", "assets", "protocol.tar", "smoke"))
    initial.mkdir()
    (initial / "resume.pt").write_bytes(b"stub")
    assets.mkdir()
    protocol.write_bytes(b"proto")
    monkeypatch.setattr(preflight, "verify_run", lambda *args: {"epoch": 100, "batch": 56, "seed": 43})

    calls = []

    def fake_run(cmd, env):
        calls.append(cmd)
        if "step-probe" in cmd:
            out = Path(cmd[cmd.index("--output") + 1])
            out.write_text(json.dumps({"status": "ok", "activation_checkpointing": False}), encoding="utf-8")
        elif "train-pilot" in cmd:
            assert cmd[2].endswith("cdcn_prnet_l4_preflight.py")
            assert "--activation-checkpointing" not in cmd
            out = Path(cmd[cmd.index("--output") + 1])
            out.mkdir(parents=True, exist_ok=True)
            report = {
                "gpu": "NVIDIA L4",
                "resumed_from_epoch": 100,
                "history": [{"epoch": i, "seconds": 28.0} for i in range(1, 103)],
                "dev_seconds": 150.0,
                "peak_train_gpu_allocated_bytes": int(19.0 * 2**30),
                "peak_train_gpu_reserved_bytes": int(21.0 * 2**30),
                "dev": {"acer_pooled": 0.0104, "threshold_from_dev": 0.0007},
            }
            (out / "pilot_result.json").write_text(json.dumps(report), encoding="utf-8")

    monkeypatch.setattr(preflight, "_run_subcommand", fake_run)
    summary = preflight.orchestrate(initial, assets, protocol, smoke_root, device="cpu")
    assert summary["selected_mode"] == "standard_allocator_tuned"
    assert summary["activation_checkpointing"] is False
    assert len(calls) == 2


def test_lab_l4_notebook_compiles_bundles_and_isolates_drive_writes():
    nb_path = ROOT / "notebooks/Face_PAD_OULU_NPU_CDCN_PRNet_Continue_Train_Dev_Lab_L4.ipynb"
    cells = json.loads(nb_path.read_text(encoding="utf-8"))["cells"]
    assert len(cells) == 6
    for cell in cells:
        if cell["cell_type"] == "code":
            compile("".join(cell["source"]), nb_path.name, "exec")

    cell1 = "".join(cells[1]["source"])
    assert 'LAB_BASE = Path("/content/drive/MyDrive/face-pad-lab/cdcn-prnet-train-pilot-p1")' in cell1
    assert 'SRC_BASE = Path("/content/drive/MyDrive/face-pad/cdcn-prnet-train-pilot-p1")' in cell1
    assert 'PYTORCH_CUDA_ALLOC_CONF' in cell1

    bundle_ast = ast.parse("".join(cells[2]["source"]))
    bundle = base64.b64decode(ast.literal_eval(bundle_ast.body[1].value))
    with tarfile.open(fileobj=io.BytesIO(gzip.decompress(bundle))) as archive:
        for rel in (
            "src/deepface_pad/models/cdcn_official.py",
            "scripts/cdcn_prnet_dev_schedule.py",
            "scripts/cdcn_prnet_train_pilot.py",
            "scripts/cdcn_prnet_l4_preflight.py",
        ):
            assert archive.extractfile(rel).read() == (ROOT / rel).read_bytes()

    cell3 = "".join(cells[3]["source"])
    assert "readonly-restore" in cell3
    assert "--dev-cache" not in cell3
    assert "SRC_CACHE.mkdir" not in cell3

    cell5 = "".join(cells[5]["source"])
    assert "cdcn_prnet_l4_preflight.py" in cell5
    assert '"continue-schedule"' in cell5
    assert 'LAB_BASE / "dev-continuation-p1/from100-seed43-to1300-every50"' in cell5
    assert '"--activation-checkpointing"' in cell5


def test_continue_schedule_patches_option_1a_and_restores_original_globals(tmp_path, monkeypatch):
    initial, assets, protocol, out = (tmp_path / n for n in ("initial", "assets", "protocol.tar", "out"))
    initial.mkdir()
    assets.mkdir()
    protocol.write_bytes(b"proto")
    seen = {}

    orig_cdcn = preflight.pilot_module.OfficialCDCN
    orig_env = preflight.schedule_module.training_environment
    monkeypatch.setenv("PYTORCH_CUDA_ALLOC_CONF", preflight.ALLOC_CONF)
    monkeypatch.setenv("PYTORCH_ALLOC_CONF", preflight.ALLOC_CONF)

    def fake_continue(init_arg, assets_arg, proto_arg, out_arg, device, **kwargs):
        seen["cdcn_cls"] = preflight.pilot_module.OfficialCDCN
        seen["env"] = preflight.schedule_module.training_environment(device)
        seen["kwargs"] = kwargs

    monkeypatch.setattr(preflight.schedule_module, "continue_training", fake_continue)
    preflight.run_continue_schedule(
        initial, assets, protocol, out, torch.device("cpu"),
        epochs=110, dev_every=5, checkpoint_every=1, workers=2, activation_checkpointing=True,
    )
    assert seen["cdcn_cls"] is preflight.CheckpointedOfficialCDCN
    assert seen["env"]["activation_checkpointing"] is True
    assert seen["env"]["pytorch_cuda_alloc_conf"] == preflight.ALLOC_CONF
    assert seen["env"]["pytorch_alloc_conf"] == preflight.ALLOC_CONF
    assert preflight.pilot_module.OfficialCDCN is orig_cdcn
    assert preflight.schedule_module.training_environment is orig_env
