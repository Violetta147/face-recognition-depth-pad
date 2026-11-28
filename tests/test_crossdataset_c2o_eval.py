"""Tests for Cross-Dataset CASIA -> OULU-NPU P1 zero-shot evaluation and notebook."""
from __future__ import annotations

import ast
import base64
import builtins
import importlib.util
import io
import json
from pathlib import Path
import sys
import tarfile
from types import SimpleNamespace

import pandas as pd
import pytest
import torch
import yaml


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
try:
    import crossdataset_c2o_eval as c2o
finally:
    sys.path.pop(0)


def _sha256(path: Path) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _make_fake_casia_runs(tmp_path: Path, monkeypatch) -> Path:
    runs_root = tmp_path / "casia_runs"
    runs_root.mkdir()
    for key, spec in c2o.LOCKED_CASIA_RUNS.items():
        rdir = runs_root / spec["run_id"]
        rdir.mkdir()
        ckpt_path = rdir / "best.ckpt"
        torch.save({"model": {"w": torch.tensor([1.0])}}, ckpt_path)
        monkeypatch.setitem(spec, "best_ckpt_sha256", _sha256(ckpt_path))
        cfg = {
            "model": {"name": "cdcn_official_head" if spec["model_family"] != "E1" else "cdcn_official"},
            "data": {"image_size": 256, "normalization": "cdcn_official"},
            "evaluation": {"aggregation": "mean"},
        }
        (rdir / "config.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
        (rdir / "threshold.json").write_text(
            json.dumps({"threshold": 0.5, "source": "validation"}), encoding="utf-8"
        )
    return runs_root


def test_verify_casia_run_accepts_locked_and_rejects_tampering(tmp_path, monkeypatch) -> None:
    runs_root = _make_fake_casia_runs(tmp_path, monkeypatch)
    rdir, cfg, thr, ckpt_sha = c2o.verify_casia_run(runs_root, "E1_43")
    assert rdir.name == c2o.LOCKED_CASIA_RUNS["E1_43"]["run_id"]
    assert thr == 0.5
    assert ckpt_sha == c2o.LOCKED_CASIA_RUNS["E1_43"]["best_ckpt_sha256"]

    (rdir / "best.ckpt").write_bytes(b"tampered")
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        c2o.verify_casia_run(runs_root, "E1_43")


def test_evaluate_c2o_writes_summary_metrics_and_blocks_overwrite(tmp_path, monkeypatch) -> None:
    runs_root = _make_fake_casia_runs(tmp_path, monkeypatch)
    oulu_root = tmp_path / "oulu"
    oulu_root.mkdir()
    manifest = oulu_root / "test.csv"
    manifest.write_text("dummy\n", encoding="utf-8")

    test_df = pd.DataFrame({
        "video_id": ["1_3_36_1", "1_3_37_1", "1_3_36_2", "1_3_36_3", "1_3_36_4", "1_3_36_5"],
        "attack_type": ["live", "live", "print1", "print2", "replay1", "replay2"],
        "label": [1, 1, 0, 0, 0, 0],
    })

    fake_model = SimpleNamespace(to=lambda dev: fake_model, load_state_dict=lambda state: None)
    monkeypatch.setattr(c2o, "PadDataset", lambda *a, **kw: ["dummy"])
    monkeypatch.setattr(c2o, "DataLoader", lambda ds, **kw: ds)
    monkeypatch.setattr(c2o, "build_model", lambda cfg: fake_model)

    call_counter = {"n": 0}

    def fake_score_loader(model, loader, device):
        call_counter["n"] += 1
        # Give slightly higher scores for live vs spoof so ROC AUC is deterministic and > 0.5
        s_live = 0.8 if call_counter["n"] % 2 == 0 else 0.7
        return pd.DataFrame({
            "sample_id": [f"s{i}" for i in range(6)],
            "video_id": test_df["video_id"].tolist(),
            "label": [1, 1, 0, 0, 0, 0],
            "score": [s_live, 0.4, 0.2, 0.6, 0.1, 0.3],
        })

    monkeypatch.setattr(c2o, "score_loader", fake_score_loader)
    out = tmp_path / "out"
    payload = c2o.evaluate_c2o(runs_root, oulu_root, manifest, test_df, out, torch.device("cpu"))

    assert (out / "c2o_metrics.json").is_file()
    assert (out / "c2o_summary.csv").is_file()
    assert len(payload["models"]) == 7
    assert "three_seed_e1_vs_e3" in payload
    assert set(payload["three_seed_e1_vs_e3"]["paired_delta_acer_max_e3_minus_e1"]["by_seed"]) == {"43", "44", "45"}
    for key in c2o.LOCKED_CASIA_RUNS:
        assert (out / "scores" / f"{key}_test_scores.csv").is_file()

    with pytest.raises(FileExistsError):
        c2o.evaluate_c2o(runs_root, oulu_root, manifest, test_df, out, torch.device("cpu"))


def test_c2o_notebook_bundle_isolation_and_ast_clean() -> None:
    nb_path = ROOT / "notebooks/Face_PAD_CrossDataset_CASIA_to_OULU_P1_Eval.ipynb"
    assert nb_path.is_file(), f"Missing built notebook: {nb_path}"
    cells = json.loads(nb_path.read_text(encoding="utf-8"))["cells"]

    cell1 = "".join(cells[1]["source"])
    assert "face-pad-lab/cross-dataset-c2o" in cell1
    assert "face-pad/runs" in cell1

    cell2 = "".join(cells[2]["source"])
    scope = {}
    exec(cell2.split("\nimport base64", 1)[0], scope)
    with tarfile.open(fileobj=io.BytesIO(base64.b64decode(scope["BUNDLE"])), mode="r:gz") as archive:
        extracted = archive.extractfile("scripts/crossdataset_c2o_eval.py").read()
        assert extracted == (ROOT / "scripts/crossdataset_c2o_eval.py").read_bytes()

    # AST sequential scope verification across all code cells
    defined = set(dir(builtins))

    class _Checker(ast.NodeVisitor):
        def __init__(self, env):
            self.scopes = [env]
            self.undef = []

        def visit_Import(self, node):
            for a in node.names:
                self.scopes[-1].add(a.asname or a.name.split(".")[0])

        def visit_ImportFrom(self, node):
            for a in node.names:
                self.scopes[-1].add(a.asname or a.name)

        def visit_FunctionDef(self, node):
            self.scopes[-1].add(node.name)
            local = {a.arg for a in node.args.posonlyargs + node.args.args + node.args.kwonlyargs}
            self.scopes.append(local)
            for s in node.body:
                self.visit(s)
            self.scopes.pop()

        def visit_ExceptHandler(self, node):
            if node.type:
                self.visit(node.type)
            if node.name:
                self.scopes[-1].add(node.name)
            for s in node.body:
                self.visit(s)

        def visit_Name(self, node):
            if isinstance(node.ctx, ast.Store):
                self.scopes[-1].add(node.id)
            elif isinstance(node.ctx, ast.Load) and not any(node.id in s for s in reversed(self.scopes)):
                self.undef.append((node.lineno, node.id))

        def visit_comprehension(self, node):
            self.visit(node.iter)
            self.visit(node.target)
            for c in node.ifs:
                self.visit(c)

        def _comp(self, gens, *exprs):
            self.scopes.append(set())
            for g in gens:
                self.visit_comprehension(g)
            for e in exprs:
                self.visit(e)
            self.scopes.pop()

        def visit_ListComp(self, n): self._comp(n.generators, n.elt)
        def visit_GeneratorExp(self, n): self._comp(n.generators, n.elt)
        def visit_SetComp(self, n): self._comp(n.generators, n.elt)
        def visit_DictComp(self, n): self._comp(n.generators, n.key, n.value)

    checker = _Checker(defined)
    for cell in cells[1:]:
        checker.visit(ast.parse("".join(cell["source"])))
    assert checker.undef == [], f"Undefined global names in C->O notebook: {checker.undef}"
