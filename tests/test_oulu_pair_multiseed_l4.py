"""Tests for OULU P1 (3DDFA V2) Multi-Seed L4/A100 runner and notebook."""
from __future__ import annotations

import ast
import base64
import builtins
import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile

import pytest
import torch
import yaml


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
try:
    import oulu_pair_multiseed_l4 as multiseed
finally:
    sys.path.pop(0)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_e1_and_pair_seed_config_match_seed43_protocol(tmp_path) -> None:
    root = tmp_path / "full-p1-v1"
    starter = tmp_path / "starter"
    starter.mkdir()
    e1_cfg = multiseed.e1_seed_config(root, starter / "runs", 44, batch_size=16)
    assert e1_cfg["seed"] == 44
    assert e1_cfg["training"]["batch_size"] == 16
    assert e1_cfg["training"]["precision"] == "bf16"
    assert e1_cfg["training"]["lr"] == 1e-4
    assert e1_cfg["training"]["weight_decay"] == 5e-5
    assert e1_cfg["training"]["epochs"] == 5

    (starter / "config.yaml").write_text(yaml.safe_dump(e1_cfg, sort_keys=False), encoding="utf-8")
    torch.save({"model": {"w": torch.tensor([1.0])}}, starter / "best.ckpt")
    for name in ("threshold.json", "metrics.json", "train_log.csv", "checkpoint_selection.json", "runtime.json", "depth_input_snapshot.json"):
        (starter / name).write_text("{}", encoding="utf-8")

    lock = {
        "protocol": 1,
        "seed": 44,
        "depth_zip_sha256": multiseed.DEPTH_SHA,
        "sha256": {name: _sha256(starter / name) for name in multiseed.ARTIFACTS},
    }
    (starter / "e1_dev_lock.json").write_text(json.dumps(lock), encoding="utf-8")

    cfg_e1 = multiseed.pair_seed_config(root, starter, tmp_path / "pair_runs", multiseed.DEPTH_SHA, "E1_CONTINUE", 44)
    cfg_e3 = multiseed.pair_seed_config(root, starter, tmp_path / "pair_runs", multiseed.DEPTH_SHA, "E3_JOINT_BCE", 44)
    assert cfg_e1["model"]["name"] == "cdcn_official"
    assert cfg_e3["model"]["name"] == "cdcn_official_head"
    assert cfg_e3["loss"]["classification"] == "bce" and cfg_e3["loss"]["lambda_cls"] == 1.0
    assert cfg_e1["training"]["loader_seed"] == cfg_e3["training"]["loader_seed"] == 44

    with pytest.raises(ValueError, match="seed"):
        multiseed.e1_seed_config(root, starter / "runs", 42)


def test_multiseed_l4_notebook_bundle_guards_and_ast_clean() -> None:
    nb_path = ROOT / "notebooks/Face_PAD_OULU_NPU_E1_E3_Pair_MultiSeed_L4.ipynb"
    assert nb_path.is_file(), f"Missing built notebook: {nb_path}"
    cells = json.loads(nb_path.read_text(encoding="utf-8"))["cells"]

    cell1 = "".join(cells[1]["source"])
    assert "SEED = 44" in cell1
    assert "is_bf16_supported()" in cell1
    assert "face-pad-lab/oulu-fast-p1/cdcn-pair-p1" in cell1
    assert "/content/deepface-pad-oulu-depth" in cell1

    cell2 = "".join(cells[2]["source"])
    scope = {}
    exec(cell2.split("\nfrom pathlib", 1)[0].split("\nimport base64", 1)[0], scope)
    # Extract BUNDLE from cell index 2
    ns = {}
    for line in cell2.splitlines():
        if line.startswith("BUNDLE_SHA256 =") or line.startswith("BUNDLE ="):
            break
    bundle_part = cell2.split("BUNDLE_SHA256 =", 1)[1].split("import base64", 1)[0]
    exec("BUNDLE_SHA256 =" + bundle_part, ns)
    with tarfile.open(fileobj=io.BytesIO(base64.b64decode(ns["BUNDLE"])), mode="r:gz") as archive:
        extracted = archive.extractfile("scripts/oulu_pair_multiseed_l4.py").read()
        assert extracted == (ROOT / "scripts/oulu_pair_multiseed_l4.py").read_bytes()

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
    assert checker.undef == [], f"Undefined global names in MultiSeed L4 notebook: {checker.undef}"
