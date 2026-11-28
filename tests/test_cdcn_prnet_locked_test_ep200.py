import base64
import io
import json
from pathlib import Path
import sys
import tarfile
from types import SimpleNamespace

import pandas as pd
import pytest
import torch

from deepface_pad.oulu_npu import expected_ids


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
try:
    import cdcn_prnet_locked_test_ep200 as locked_ep200
finally:
    sys.path.pop(0)


@pytest.fixture
def ep200_protocol(tmp_path, monkeypatch):
    protocol = tmp_path / "Protocols.tar"
    records = "".join(
        f"{1 if a == 1 else -1 if a < 4 else -2},{p}_{s}_{u:02d}_{a}\n"
        for p, s, u, a in sorted(expected_ids(1, None, "test"))
    ).encode()
    with tarfile.open(protocol, "w") as archive:
        member = tarfile.TarInfo("Protocols/Protocol_1/Test.txt")
        member.size = len(records)
        archive.addfile(member, io.BytesIO(records))
    monkeypatch.setitem(locked_ep200.LOCK, "protocol_sha256", locked_ep200.sha(protocol))
    return protocol


def _make_ep200_run(tmp_path, monkeypatch):
    run = tmp_path / locked_ep200.RUN_NAME
    run.mkdir()
    checkpoint = run / "checkpoint.pt"
    torch.save({"weight": torch.tensor([1.0])}, checkpoint)
    monkeypatch.setitem(locked_ep200.LOCK, "checkpoint_sha256", locked_ep200.sha(checkpoint))
    threshold = locked_ep200.LOCK["threshold_from_dev"]
    report = {
        key: locked_ep200.LOCK[key]
        for key in ("checkpoint_sha256", "assets_manifest_sha256", "seed", "batch")
    }
    report.update(
        mode="full",
        train_videos=1200,
        dev_videos=900,
        dev_frames_per_video=8,
        architecture_source_commit=locked_ep200.OFFICIAL_CDCN_PROVENANCE["git_commit"],
        dev={"threshold_from_dev": threshold},
        history=[{"epoch": epoch} for epoch in range(1, 201)],
    )
    report_path = run / "pilot_result.json"
    report_path.write_text(json.dumps(report), encoding="utf-8")
    monkeypatch.setitem(locked_ep200.LOCK, "dev_report_sha256", locked_ep200.sha(report_path))
    return run, report_path, report, checkpoint


def test_verify_run_accepts_locked_ep200_and_rejects_tampering(tmp_path, ep200_protocol, monkeypatch):
    run, report_path, report, checkpoint = _make_ep200_run(tmp_path, monkeypatch)
    binding = locked_ep200.verify_run(run, ep200_protocol)
    assert binding["epoch"] == 200
    assert binding["training_run"] == locked_ep200.RUN_NAME

    bad_report = dict(report, history=[{"epoch": epoch} for epoch in range(1, 101)])
    report_path.write_text(json.dumps(bad_report), encoding="utf-8")
    with pytest.raises(ValueError, match="Dev report SHA-256"):
        locked_ep200.verify_run(run, ep200_protocol)

    report_path.write_text(json.dumps(report), encoding="utf-8")
    checkpoint.write_text("tampered", encoding="utf-8")
    with pytest.raises(ValueError, match="checkpoint SHA-256"):
        locked_ep200.verify_run(run, ep200_protocol)


def test_evaluate_ep200_writes_pooled_and_oulu_max_audit_and_blocks_overwrite(
    tmp_path, ep200_protocol, monkeypatch
):
    run, _, _, _ = _make_ep200_run(tmp_path, monkeypatch)
    output, work = tmp_path / "output", tmp_path / "scoring"
    output.mkdir()
    (output / "test_lock.json").write_text(
        json.dumps(locked_ep200.verify_run(run, ep200_protocol)), encoding="utf-8"
    )
    (tmp_path / "smoke_summary.json").write_text("{}", encoding="utf-8")

    model = SimpleNamespace(to=lambda device: model, load_state_dict=lambda state: None)
    monkeypatch.setattr(locked_ep200, "OfficialCDCN", lambda theta: model)
    videos = {
        "1_3_36_1": [],  # live -> rejected (<= threshold)
        "1_3_37_1": [],  # live -> accepted (> threshold)
        "1_3_36_2": [],  # print -> rejected (<= threshold)
        "1_3_36_3": [],  # print -> accepted (> threshold)
        "1_3_36_4": [],  # replay -> rejected (<= threshold)
        "1_3_36_5": [],  # replay -> rejected (<= threshold)
    }
    monkeypatch.setattr(locked_ep200, "load_test_videos", lambda *args: videos)
    threshold = locked_ep200.LOCK["threshold_from_dev"]

    def fake_score(model, assets, found_videos, batch, device, *, split):
        assert split == "Test" and batch == 56 and found_videos == videos
        return pd.DataFrame({
            "video_id": list(videos),
            "label": [1, 1, 0, 0, 0, 0],
            "score": [threshold, threshold * 2, threshold * 0.5, threshold * 1.5, threshold * 0.5, threshold],
        })

    monkeypatch.setattr(locked_ep200, "score_videos", fake_score)
    locked_ep200.evaluate(run, tmp_path, ep200_protocol, work, output, torch.device("cpu"))

    scores_df = pd.read_csv(output / "test_scores.csv")
    assert list(scores_df.columns) == ["video_id", "label", "score"]
    metrics = json.loads((output / "test_metrics.json").read_text(encoding="utf-8"))
    assert metrics["epoch"] == 200
    assert metrics["threshold_from_dev"] == threshold
    assert metrics["test"]["live_rejected"] == 1 and metrics["test"]["attack_accepted"] == 1
    assert metrics["test"]["bpcer"] == 0.5
    assert metrics["test"]["apcer_pooled"] == 0.25
    assert metrics["test"]["acer_pooled"] == 0.375
    assert metrics["test_oulu_max_audit"]["apcer_print"] == 0.5
    assert metrics["test_oulu_max_audit"]["apcer_replay"] == 0.0
    assert metrics["test_oulu_max_audit"]["apcer_max"] == 0.5
    assert metrics["test_oulu_max_audit"]["acer_max"] == 0.5
    assert 0.0 <= metrics["test_oulu_max_audit"]["auc"] <= 1.0
    assert locked_ep200.sha(output / "test_scores.csv") == metrics["test_scores_sha256"]

    with pytest.raises(FileExistsError):
        locked_ep200.evaluate(run, tmp_path, ep200_protocol, work, output, torch.device("cpu"))


def test_ep200_notebook_bundles_current_code_and_isolates_drive_writes():
    notebook = ROOT / "notebooks/Face_PAD_OULU_NPU_CDCN_PRNet_Locked_Test_Epoch200.ipynb"
    cells = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
    for cell in cells[1:]:
        compile("".join(cell["source"]), str(notebook), "exec")

    cell1 = "".join(cells[1]["source"])
    assert "import os" in cell1
    assert "import shutil" in cell1
    assert "test-cache/0b7b46e9586477eb911e" in cell1
    assert "face-pad-lab/cdcn-prnet-train-pilot-p1" in cell1
    assert "epoch-0200-attempt-1795853596942624587" in cell1

    import ast
    import builtins

    defined = set(dir(builtins))

    class _ScopeChecker(ast.NodeVisitor):
        def __init__(self, env):
            self.scopes = [env]
            self.undef = []

        def _is_def(self, name):
            return any(name in s for s in reversed(self.scopes))

        def visit_Import(self, node):
            for alias in node.names:
                self.scopes[-1].add(alias.asname or alias.name.split(".")[0])

        def visit_ImportFrom(self, node):
            for alias in node.names:
                self.scopes[-1].add(alias.asname or alias.name)

        def visit_FunctionDef(self, node):
            self.scopes[-1].add(node.name)
            local = {a.arg for a in node.args.posonlyargs + node.args.args + node.args.kwonlyargs}
            if node.args.vararg:
                local.add(node.args.vararg.arg)
            if node.args.kwarg:
                local.add(node.args.kwarg.arg)
            self.scopes.append(local)
            for stmt in node.body:
                self.visit(stmt)
            self.scopes.pop()

        def visit_ClassDef(self, node):
            self.scopes[-1].add(node.name)
            for base in node.bases:
                self.visit(base)
            self.scopes.append(set())
            for stmt in node.body:
                self.visit(stmt)
            self.scopes.pop()

        def visit_ExceptHandler(self, node):
            if node.type:
                self.visit(node.type)
            if node.name:
                self.scopes[-1].add(node.name)
            for stmt in node.body:
                self.visit(stmt)

        def visit_Name(self, node):
            if isinstance(node.ctx, ast.Store):
                self.scopes[-1].add(node.id)
            elif isinstance(node.ctx, ast.Load) and not self._is_def(node.id):
                self.undef.append((node.lineno, node.id))

        def visit_comprehension(self, node):
            self.visit(node.iter)
            self.visit(node.target)
            for cond in node.ifs:
                self.visit(cond)

        def _visit_comp(self, generators, *exprs):
            self.scopes.append(set())
            for gen in generators:
                self.visit_comprehension(gen)
            for expr in exprs:
                self.visit(expr)
            self.scopes.pop()

        def visit_ListComp(self, node):
            self._visit_comp(node.generators, node.elt)

        def visit_GeneratorExp(self, node):
            self._visit_comp(node.generators, node.elt)

        def visit_SetComp(self, node):
            self._visit_comp(node.generators, node.elt)

        def visit_DictComp(self, node):
            self._visit_comp(node.generators, node.key, node.value)

    checker = _ScopeChecker(defined)
    for cell in cells[1:]:
        checker.visit(ast.parse("".join(cell["source"])))
    assert checker.undef == [], f"Undefined global names in notebook: {checker.undef}"

    cell2 = "".join(cells[2]["source"])
    scope = {}
    exec(cell2.split("\nimport base64", 1)[0], scope)
    with tarfile.open(fileobj=io.BytesIO(base64.b64decode(scope["BUNDLE"])), mode="r:gz") as archive:
        for script in ("cdcn_prnet_locked_test_ep200", "cdcn_prnet_locked_test", "cdcn_prnet_train_pilot", "cdcn_prnet_expanded"):
            name = f"scripts/{script}.py"
            assert archive.extractfile(name).read() == (ROOT / name).read_bytes()

    cell3 = "".join(cells[3]["source"])
    assert "--restore-only" in cell3
    assert "cdcn_prnet_locked_test_ep200" in cell3
    cell4 = "".join(cells[4]["source"])
    assert "cdcn_prnet_locked_test_ep200.py" in cell4
