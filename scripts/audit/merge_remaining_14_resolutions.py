#!/usr/bin/env python3
"""Merge 14 validated adoption resolutions into sync_resolutions.json (read production hashes)."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[1]
_ROOT = _SCRIPTS.parent
_RES = _SCRIPTS / "content_sync" / "sync_resolutions.json"
_VALID = _ROOT / "docs" / "audit" / "adoption-candidate-validation.json"
ADOPTED = {
    "basic-mathematics/essence-linear-algebra/03-linear-transformations-and-matrices",
    "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    existing = json.loads(_RES.read_text(encoding="utf-8"))
    keep = [
        r
        for r in existing["resolutions"]
        if r["lesson_id"] in ADOPTED
    ]
    if len(keep) != 2:
        print(f"Expected 2 adopted resolutions; found {len(keep)}", file=sys.stderr)
        return 1

    validation = json.loads(_VALID.read_text(encoding="utf-8"))
    new_entries = []
    for row in validation["eligible"]:
        lid = row["lesson_id"]
        if lid in ADOPTED:
            continue
        src = Path(row["source_path"]) if row.get("source_path") else None
        dest = _ROOT / "src" / "content" / "docs" / row["destination_mdx"]
        live_src = sha256_file(src) if src and src.is_file() else None
        live_dest = sha256_file(dest) if dest.is_file() else None
        if live_src != row["source_sha256"] or live_dest != row["destination_sha256"]:
            print(f"HASH MISMATCH {lid}", file=sys.stderr)
            return 2
        new_entries.append(
            {
                "lesson_id": lid,
                "decision": "adopt_source",
                "source_sha256": live_src,
                "destination_sha256": live_dest,
                "notes": (
                    f"Batch remaining-14: {row.get('diff_reason')}; "
                    f"LessonEmbed={row.get('lesson_embed_usages', 0)}; "
                    f"prepared_drift={row.get('assets_prepared_drift', 0)}"
                ),
            }
        )

    if len(new_entries) != 14:
        print(f"Expected 14 new resolutions; got {len(new_entries)}", file=sys.stderr)
        return 3

    ordered = keep + sorted(new_entries, key=lambda r: r["lesson_id"])
    _RES.write_text(
        json.dumps({"resolutions": ordered}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {_RES} with {len(ordered)} resolutions (2 adopted + 14 pending)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())