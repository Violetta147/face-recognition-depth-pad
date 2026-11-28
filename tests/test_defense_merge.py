import importlib.util
from pathlib import Path

import pytest


spec = importlib.util.spec_from_file_location(
    "plan_defense_merge", Path(__file__).resolve().parents[1] / "scripts/plan_defense_merge.py"
)
merge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(merge)


def sources(tmp_path):
    for relative, _ in merge.SOURCES:
        (tmp_path / relative).mkdir(parents=True)
    return tmp_path


def put(base, relative, content):
    path = base / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path


def test_identical_bytes_collapse_and_selected_package_wins(tmp_path):
    base = sources(tmp_path)
    put(base, "Nộp trước bảo vệ/Nhóm 01/Paper & Giải trình/paper.pdf", b"same")
    put(base, "Nhom 01/Docs/Paper & Giai trinh/paper.pdf", b"same")
    put(base, "In/paper.pdf", b"same")
    result = merge.plan(base)
    assert result["source_count"] == 3
    assert result["unique_count"] == 1
    assert {e["target"] for e in result["entries"]} == {"Paper & Giải trình/paper.pdf"}
    assert not (base / merge.DESTINATION).exists()


def test_different_source_archives_and_instructions_remain_paired(tmp_path):
    base = sources(tmp_path)
    for prefix, data in [("Nộp trước bảo vệ/Nhóm 01/Source Code", b"new"),
                         ("Nhom 01/Source code", b"old")]:
        put(base, prefix + "/source.zip", data)
        put(base, prefix + "/CHAY_LAI.md", data + b" instructions")
    result = merge.plan(base)
    assert result["unique_count"] == 4
    assert {e["target"] for e in result["entries"]} == {
        "Source Code/source.zip", "Source Code/CHAY_LAI.md",
        "Source Code/Phiên bản trước/source.zip", "Source Code/Phiên bản trước/CHAY_LAI.md",
    }


def test_different_content_cannot_overwrite_same_destination(tmp_path):
    base = sources(tmp_path)
    put(base, "Nộp trước bảo vệ/Nhóm 01/Paper & Giải trình/paper.pdf", b"one")
    put(base, "Nhom 01/Docs/Paper & Giai trinh/paper.pdf", b"two")
    with pytest.raises(ValueError, match="collide"):
        merge.plan(base)


def test_existing_destination_is_not_overwritten(tmp_path):
    base = sources(tmp_path)
    (base / merge.DESTINATION).mkdir()
    with pytest.raises(FileExistsError):
        merge.plan(base)
