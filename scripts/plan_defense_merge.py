"""Plan a byte-preserving merge of the three existing defense packages.

Prints JSON only. Does not move files, create documents, or run old builders.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


SOURCES = (
    ("Nộp trước bảo vệ/Nhóm 01", "selected"),
    ("Nhom 01", "older"),
    ("In", "print"),
)
DESTINATION = "Nhóm 01 hợp nhất"


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def target_name(relative: str, kind: str) -> str:
    if kind == "selected":
        if relative == "ĐỌC TRƯỚC.md":
            return "Hướng dẫn/Phiên bản trước/ĐỌC TRƯỚC_15-11.md"
        if relative.endswith(".inspect.ndjson"):
            return "Slide/Kiểm tra/" + Path(relative).name
        return relative
    if kind == "print":
        return "Bản in lịch sử/" + relative
    prefixes = {
        "Docs/Report_Final/": "Report_Final/Phiên bản trước/",
        "Docs/Paper & Giai trinh/": "Paper & Giải trình/",
        "Docs/Paper Tham khao/": "Paper Tham khảo/",
        "Docs/Slide/": "Slide/Phiên bản trước/",
        "Source code/": "Source Code/Phiên bản trước/",
        "DataSet/": "Dữ liệu/",
    }
    for source, target in prefixes.items():
        if relative.startswith(source):
            return target + relative[len(source):]
    return "Hướng dẫn/Phiên bản trước/" + relative


def plan(base: Path) -> dict:
    base = base.resolve()
    if (base / DESTINATION).exists():
        raise FileExistsError("Destination exists; verify the previous manifest first")
    entries, by_hash, targets = [], {}, set()
    for source, kind in SOURCES:
        folder = base / source
        if not folder.is_dir() or folder.is_symlink():
            raise ValueError(f"Missing or linked source: {folder}")
        for path in sorted(folder.rglob("*")):
            if path.is_symlink() or path.is_junction():
                raise ValueError(f"Linked path requires separate review: {path}")
            if not path.is_file():
                continue
            checksum = digest(path)
            duplicate = checksum in by_hash
            if duplicate:
                target = by_hash[checksum]
            else:
                target = target_name(path.relative_to(folder).as_posix(), kind)
                if target.casefold() in targets:
                    raise ValueError(f"Different contents would collide: {target}")
                targets.add(target.casefold())
                by_hash[checksum] = target
            entries.append({
                "source": path.relative_to(base).as_posix(),
                "target": target,
                "sha256": checksum,
                "bytes": path.stat().st_size,
                "duplicate": duplicate,
            })
    return {
        "schema_version": 1,
        "source_roots": [name for name, _ in SOURCES],
        "destination": DESTINATION,
        "source_count": len(entries),
        "unique_count": len(by_hash),
        "duplicate_count": len(entries) - len(by_hash),
        "source_bytes": sum(e["bytes"] for e in entries),
        "unique_bytes": sum(e["bytes"] for e in entries if not e["duplicate"]),
        "entries": entries,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, required=True)
    print(json.dumps(plan(parser.parse_args().base), ensure_ascii=False, indent=2))
