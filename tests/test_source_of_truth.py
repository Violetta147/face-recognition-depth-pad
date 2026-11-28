"""Automated verification of docs/research/SOURCE_OF_TRUTH.{json,md} against locked evidence."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import sys
import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]
SSOT_JSON_PATH = REPO_ROOT / "docs" / "research" / "SOURCE_OF_TRUTH.json"
SSOT_MD_PATH = REPO_ROOT / "docs" / "research" / "SOURCE_OF_TRUTH.md"


def _load_json(rel_path: str) -> dict:
    return json.loads((REPO_ROOT / rel_path).read_text(encoding="utf-8"))


def _load_ep200_module():
    script_path = REPO_ROOT / "scripts" / "cdcn_prnet_locked_test_ep200.py"
    spec = importlib.util.spec_from_file_location("cdcn_prnet_locked_test_ep200", script_path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    scripts_dir = str(REPO_ROOT / "scripts")
    sys.path.insert(0, scripts_dir)
    try:
        spec.loader.exec_module(module)
    finally:
        if sys.path and sys.path[0] == scripts_dir:
            sys.path.pop(0)
    return module


def test_source_of_truth_schema_and_files_exist() -> None:
    assert SSOT_JSON_PATH.exists(), f"Missing {SSOT_JSON_PATH}"
    assert SSOT_MD_PATH.exists(), f"Missing {SSOT_MD_PATH}"

    ssot = json.loads(SSOT_JSON_PATH.read_text(encoding="utf-8"))
    required_keys = {
        "schema_version",
        "updated_at",
        "defense",
        "locked_decisions",
        "audit_corrections",
        "cost_a100",
        "bootstrap_20k",
        "cross_dataset_c2o",
        "branches",
        "ep200_lock",
        "provenance",
    }
    assert required_keys.issubset(ssot.keys())
    assert set(ssot["branches"].keys()) == {
        "branch_a_casia_3ddfa",
        "branch_b_oulu_3ddfa",
        "branch_c_oulu_prnet",
    }
    for rel in ssot["provenance"].values():
        assert (REPO_ROOT / rel).exists(), f"Missing provenance file: {rel}"


def test_round5_matches_locked_json() -> None:
    ssot = json.loads(SSOT_JSON_PATH.read_text(encoding="utf-8"))
    raw = _load_json("reports/ROUND_5_TEST_RESULTS_2026-10-16.json")

    r5 = ssot["branches"]["branch_a_casia_3ddfa"]["round5_seed42"]
    assert r5["source_commit"] == raw["source_commit"]
    assert r5["selected_by_validation"] == raw["selected_by_validation"]

    for name in ("E0", "E1", "E2", "E3", "E3b", "E4"):
        actual = r5["runs"][name]
        expected = raw["runs"][name]
        assert actual["run_id"] == expected["run_id"]
        assert actual["false_accepts"] == expected["false_accepts"]
        assert actual["false_rejects"] == expected["false_rejects"]
        assert actual["test_scores_sha256"] == expected["test_artifact_hashes"]["test_scores.csv"]
        for metric in ("threshold", "apcer", "bpcer", "acer", "eer", "auc"):
            assert actual[metric] == pytest.approx(expected["metrics"][metric], rel=1e-12, abs=1e-12)


def test_round6_matches_locked_json() -> None:
    ssot = json.loads(SSOT_JSON_PATH.read_text(encoding="utf-8"))
    raw = _load_json("reports/ROUND_6_RESULTS_2026-10-22.json")

    r6 = ssot["branches"]["branch_a_casia_3ddfa"]["round6_3seed"]
    assert r6["source_commit"] == raw["source_commit"]

    for key in ("E1_43", "E3_43", "E1_44", "E3_44", "E1_45", "E3_45"):
        actual = r6["runs"][key]
        expected = raw["runs"][key]
        assert actual["run_id"] == expected["run_id"]
        assert actual["false_accepts"] == expected["false_accepts"]
        assert actual["false_rejects"] == expected["false_rejects"]
        for metric in ("threshold", "apcer", "bpcer", "acer", "eer", "auc"):
            assert actual[metric] == pytest.approx(expected["test"][metric], rel=1e-12, abs=1e-12)

    for model in ("E1", "E3"):
        for metric in ("apcer", "bpcer", "acer", "eer", "auc"):
            assert r6["summary"][model][metric]["mean"] == pytest.approx(
                raw["summary"][model][metric]["mean"], rel=1e-12, abs=1e-12
            )
            assert r6["summary"][model][metric]["sample_sd_ddof1"] == pytest.approx(
                raw["summary"][model][metric]["sample_sd_ddof1"], rel=1e-12, abs=1e-12
            )

    for seed in ("43", "44", "45"):
        assert r6["paired_delta"]["by_seed"][seed] == pytest.approx(
            raw["paired_delta"]["by_seed"][seed], rel=1e-12, abs=1e-12
        )
        assert r6["paired_video_errors"][seed] == raw["paired_video_errors"][seed]

    assert r6["paired_delta"]["delta_mean"] == pytest.approx(
        raw["paired_delta"]["delta_mean"], rel=1e-12, abs=1e-12
    )
    assert r6["paired_delta"]["delta_sample_sd_ddof1"] == pytest.approx(
        raw["paired_delta"]["delta_sample_sd_ddof1"], rel=1e-12, abs=1e-12
    )


def test_cost_matches_locked_json() -> None:
    ssot = json.loads(SSOT_JSON_PATH.read_text(encoding="utf-8"))
    raw = _load_json("reports/ROUND_6_COST_RESULTS_2026-10-22.json")

    cost = ssot["cost_a100"]
    assert cost["source_commit"] == raw["source_commit"]
    assert cost["gpu"] == raw["environment"]["gpu"]
    assert cost["measured_rows"] == raw["measured_rows"] == 3600
    assert cost["model_blocks"] == raw["model_blocks"] == 18

    for name in ("E1", "E3", "E4"):
        m_ssot = cost["models"][name]
        m_meta = raw["models"][name]
        m_perf = raw["summary"]["pooled"][name]
        assert m_ssot["run_id"] == m_meta["run_id"]
        assert m_ssot["params"] == m_meta["params"]
        assert m_ssot["parameter_bytes"] == m_meta["parameter_bytes"]
        assert m_ssot["checkpoint_file_bytes"] == m_meta["checkpoint_file_bytes"]
        assert m_ssot["cuda_p50_ms"] == pytest.approx(m_perf["cuda_event_forward_ms"]["p50"], rel=1e-12)
        assert m_ssot["cuda_p95_ms"] == pytest.approx(m_perf["cuda_event_forward_ms"]["p95"], rel=1e-12)
        assert m_ssot["host_p50_ms"] == pytest.approx(
            m_perf["synchronized_host_forward_ms"]["p50"], rel=1e-12
        )
        assert m_ssot["host_p95_ms"] == pytest.approx(
            m_perf["synchronized_host_forward_ms"]["p95"], rel=1e-12
        )

    for name in ("E3", "E4"):
        d_ssot = cost["delta_vs_E1"][name]
        d_raw = raw["delta_vs_E1"][name]
        assert d_ssot["params_added"] == d_raw["params_added"] == 1265
        assert d_ssot["params_added_percent"] == pytest.approx(d_raw["params_added_percent"], rel=1e-12)
        assert d_ssot["checkpoint_bytes_added"] == d_raw["checkpoint_bytes_added"]
        assert d_ssot["cuda_p50_delta_ms"] == pytest.approx(
            d_raw["cuda_event_forward_ms"]["p50"]["delta_ms"], rel=1e-12
        )
        assert d_ssot["cuda_p50_delta_percent"] == pytest.approx(
            d_raw["cuda_event_forward_ms"]["p50"]["delta_percent"], rel=1e-12
        )
        assert d_ssot["cuda_p95_delta_ms"] == pytest.approx(
            d_raw["cuda_event_forward_ms"]["p95"]["delta_ms"], rel=1e-12
        )
        assert d_ssot["cuda_p95_delta_percent"] == pytest.approx(
            d_raw["cuda_event_forward_ms"]["p95"]["delta_percent"], rel=1e-12
        )


def test_bootstrap_matches_locked_json() -> None:
    ssot = json.loads(SSOT_JSON_PATH.read_text(encoding="utf-8"))
    raw = _load_json("reports/defense_20261115/KHOANG_BOOTSTRAP.json")

    boot = ssot["bootstrap_20k"]
    assert boot["replicates"] == raw["replicates"] == 20000
    assert boot["rng_seed"] == raw["rng_seed"] == 20261113
    assert boot["subject_clusters"] == raw["subject_clusters"] == 30
    assert boot["round5_e1_e2_strict_video_rank_inversions"] == raw["round5_e1_e2_strict_video_rank_inversions"] == 863
    assert boot["round5_e1_e2_video_pairs"] == raw["round5_e1_e2_video_pairs"] == 64620

    assert set(boot["acer_percentile_intervals"].keys()) == set(raw["runs"].keys())
    for run_key, interval in raw["runs"].items():
        assert boot["acer_percentile_intervals"][run_key] == pytest.approx(
            interval["acer_percentile_interval"], rel=1e-12, abs=1e-12
        )

    assert set(boot["paired_acer_delta_e3_minus_e1_percentile_intervals"].keys()) == {"43", "44", "45"}
    for seed in ("43", "44", "45"):
        assert boot["paired_acer_delta_e3_minus_e1_percentile_intervals"][seed] == pytest.approx(
            raw["paired_acer_delta_e3_minus_e1_percentile_intervals"][seed], rel=1e-12, abs=1e-12
        )


def test_oulu_prnet_ep100_matches_audit_json() -> None:
    ssot = json.loads(SSOT_JSON_PATH.read_text(encoding="utf-8"))
    raw = _load_json("outputs/oulu_prnet_p1_20261122/audit/audit.json")

    ep100 = ssot["branches"]["branch_c_oulu_prnet"]["ep100_verified"]
    assert ep100["training_run"] == raw["training_run"]
    assert ep100["epoch"] == raw["epoch"] == 100
    assert ep100["threshold_from_dev"] == pytest.approx(raw["threshold_from_dev"], rel=1e-12, abs=1e-12)
    assert ep100["dev"] == raw["dev"]
    assert ep100["test"] == raw["test"]
    assert ep100["dev_auc"] == pytest.approx(raw["dev_auc"], rel=1e-12, abs=1e-12)
    assert ep100["test_auc"] == pytest.approx(raw["test_auc"], rel=1e-12, abs=1e-12)
    assert ep100["source_sha256"] == raw["source_sha256"]


def test_ep200_lock_matches_script() -> None:
    ssot = json.loads(SSOT_JSON_PATH.read_text(encoding="utf-8"))
    mod = _load_ep200_module()

    lock = ssot["ep200_lock"]
    assert lock["run_name"] == mod.RUN_NAME
    for key, val in mod.LOCK.items():
        if isinstance(val, float):
            assert lock[key] == pytest.approx(val, rel=1e-12, abs=1e-12)
        else:
            assert lock[key] == val
    assert lock["architecture_source_commit"] == mod.OFFICIAL_CDCN_PROVENANCE["git_commit"]


def test_oulu_prnet_ep200_matches_locked_metrics() -> None:
    ssot = json.loads(SSOT_JSON_PATH.read_text(encoding="utf-8"))
    raw = _load_json("outputs/oulu_prnet_p1_ep200_20261129/test_metrics.json")

    ep200 = ssot["branches"]["branch_c_oulu_prnet"]["locked_test_ep200"]
    assert ep200["status"] == "VERIFIED"
    assert ep200["run_id"] == "1795891049402413932"
    assert ep200["threshold_from_dev"] == pytest.approx(raw["threshold_from_dev"], rel=1e-12, abs=1e-12)
    assert ep200["test_scores_sha256"] == raw["test_scores_sha256"]
    assert ep200["test_assets_manifest_sha256"] == raw["test_assets_manifest_sha256"]
    assert ep200["test"] == raw["test"]
    for key, val in raw["test_oulu_max_audit"].items():
        assert ep200["test_oulu_max_audit"][key] == pytest.approx(val, rel=1e-12, abs=1e-12)


def test_cross_dataset_c2o_matches_locked_metrics() -> None:
    import hashlib

    ssot = json.loads(SSOT_JSON_PATH.read_text(encoding="utf-8"))
    raw = _load_json("outputs/cross_dataset_c2o_20261129/c2o_metrics.json")

    c2o = ssot["cross_dataset_c2o"]
    assert c2o["status"] == "DONE / LOCKED"
    assert c2o["run_id"] == "c2o-1795897765479548222"
    assert c2o["test_manifest_sha256"] == raw["test_manifest_sha256"]
    assert set(c2o["models"].keys()) == {"E1_43", "E1_44", "E1_45", "E3_43", "E3_44", "E3_45", "E4_42"}

    base_dir = REPO_ROOT / "outputs" / "cross_dataset_c2o_20261129"
    for key, expected in raw["models"].items():
        actual = c2o["models"][key]
        assert actual["checkpoint_sha256"] == expected["checkpoint_sha256"]
        assert actual["test_scores_sha256"] == expected["test_scores_sha256"]
        csv_bytes = (base_dir / actual["test_scores_csv"]).read_bytes()
        assert hashlib.sha256(csv_bytes).hexdigest() == actual["test_scores_sha256"]
        for metric in ("threshold", "apcer", "bpcer", "acer", "eer", "auc", "acer_pooled"):
            assert actual["source_threshold_metrics"][metric] == pytest.approx(
                expected["source_threshold_metrics"][metric], rel=1e-12, abs=1e-12
            )

    for model in ("E1", "E3"):
        for metric in ("auc", "eer", "acer", "acer_pooled", "apcer", "bpcer"):
            assert c2o["three_seed_e1_vs_e3"]["summary"][model][metric]["mean"] == pytest.approx(
                raw["three_seed_e1_vs_e3"]["summary"][model][metric]["mean"], rel=1e-12, abs=1e-12
            )
            assert c2o["three_seed_e1_vs_e3"]["summary"][model][metric]["sample_sd_ddof1"] == pytest.approx(
                raw["three_seed_e1_vs_e3"]["summary"][model][metric]["sample_sd_ddof1"], rel=1e-12, abs=1e-12
            )


def test_oulu_branch_b_multiseed_matches_locked_metrics() -> None:
    import hashlib

    ssot = json.loads(SSOT_JSON_PATH.read_text(encoding="utf-8"))
    raw = _load_json("outputs/oulu_pair_multiseed_20261129/multiseed_summary.json")

    ms = ssot["branches"]["branch_b_oulu_3ddfa"]["multiseed_43_45"]
    assert ms["status"] == "DONE / LOCKED"
    assert ms["matched_budget_updates"] == 3000
    assert ms["matched_wd"] == pytest.approx(5e-5, rel=1e-12, abs=1e-12)

    base_dir = REPO_ROOT / "outputs" / "oulu_pair_multiseed_20261129"
    for seed_key in ("seed43", "seed44", "seed45"):
        for branch in ("E1_CONTINUE", "E3_JOINT_BCE"):
            actual = ms["runs"][seed_key]["branches"][branch]
            expected = raw["runs"][seed_key]["branches"][branch]
            for metric in ("apcer", "bpcer", "acer", "acer_pooled", "eer", "auc", "threshold"):
                assert actual["test"][metric] == pytest.approx(expected["test"][metric], rel=1e-12, abs=1e-12)
            if seed_key in ("seed44", "seed45"):
                csv_bytes = (base_dir / actual["test_scores_csv"]).read_bytes()
                assert hashlib.sha256(csv_bytes).hexdigest() == actual["test_scores_csv_sha256"]

    for branch in ("E1_CONTINUE", "E3_JOINT_BCE"):
        for metric in ("apcer", "bpcer", "acer", "acer_pooled", "eer", "auc"):
            assert ms["summary"][branch][metric]["mean"] == pytest.approx(
                raw["summary"][branch][metric]["mean"], rel=1e-12, abs=1e-12
            )
            assert ms["summary"][branch][metric]["sample_sd_ddof1"] == pytest.approx(
                raw["summary"][branch][metric]["sample_sd_ddof1"], rel=1e-12, abs=1e-12
            )


def test_markdown_audit_invariants() -> None:
    md = SSOT_MD_PATH.read_text(encoding="utf-8")
    for token in (
        "mtcnn",
        "0,5556%",
        "VERIFIED",
        "2,7083%",
        "2,9167%",
        "0,9990625",
        "E1-Lite",
        "DG61",
        "attempt-1795853596942624587",
        "DONE / LOCKED",
        "c2o-1795897765479548222",
        "0,6787",
        "0,6730",
        "13,06",
        "10,42",
        "−2,64",
        "seed44-1795897684814563755",
        "seed45-1795900468748215302",
    ):
        assert token in md, f"Missing required token in SOURCE_OF_TRUTH.md: {token}"

    for forbidden in ("facenet-pytorch", "Drive FUSE", "PENDING_COLAB_RUN", "RUNNING_COLAB_NB2", "RUNNING_COLAB_NB4"):
        assert forbidden not in md, f"Forbidden outdated phrase found in SOURCE_OF_TRUTH.md: {forbidden}"
