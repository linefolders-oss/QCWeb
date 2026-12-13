#!/usr/bin/env python3
"""Install reviewed Linefolders merges, back up sources, emit final migration metadata."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[1]
_ROOT = _SCRIPTS.parent
_AUDIT = _ROOT / "docs" / "audit"
_LINEFOLDERS = Path(r"C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics")

if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.config import get_source_config  # noqa: E402
from content_sync.mapping import load_content_map  # noqa: E402
from content_sync.migration_preview import _split_mdx  # noqa: E402

BATCH_B_SLUGS = [
    "quantum-mechanics/module-02-mathematical-foundations-part-a/linear-algebra-refresher",
    "quantum-mechanics/module-02-mathematical-foundations-part-a/mathematical-foundations-part-a",
    "quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a",
    "quantum-mechanics/module-04-qc-foundations-continued/qc-foundations-part-c",
    "quantum-mechanics/supplementary/classical-bits-and-reversibility",
    "quantum-mechanics/supplementary/glossary",
]

MODULE_01_PLACEHOLDERS = [
    f"quantum-mechanics/module-01-pre-course/{slug}"
    for slug in (
        "01-introduction-to-linear-algebra",
        "02-scalars-and-vectors",
        "03-vector-operations",
        "04-matrices",
        "05-matrix-operations",
        "06-linear-equations",
        "07-important-formulas",
        "08-worked-examples",
        "09-questions-to-revise",
    )
]


def _slug_dir(slug: str) -> Path:
    return _AUDIT / "staging-merges" / slug.replace("/", "__")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _backup_file(path: Path, backup_root: Path) -> None:
    if not path.is_file():
        return
    rel = path.relative_to(_LINEFOLDERS)
    dest = backup_root / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, dest)


def install_batch_b_merges(backup_root: Path) -> list[dict]:
    installed: list[dict] = []
    for slug in BATCH_B_SLUGS:
        merge = _slug_dir(slug) / "proposed-merge.md"
        if not merge.is_file():
            installed.append({"lesson_id": slug, "status": "skipped", "reason": "missing proposed-merge.md"})
            continue
        entry = next(e for e in load_content_map().trackable_lesson_entries() if e.slug == slug)
        src = get_source_config().source.root / Path(entry.raw["source_directory"]) / entry.raw.get(
            "source_markdown", "notes/lecture-notes.md"
        )
        if not src.is_file():
            alt = get_source_config().source.root / entry.raw["source_markdown"]
            src = alt if alt.is_file() else src
        _backup_file(src, backup_root)
        text = merge.read_text(encoding="utf-8")
        src.parent.mkdir(parents=True, exist_ok=True)
        src.write_text(text, encoding="utf-8")
        installed.append(
            {
                "lesson_id": slug,
                "status": "installed",
                "linefolders_path": str(src.relative_to(_LINEFOLDERS)).replace("\\", "/"),
                "sha256": _sha256_file(src),
            }
        )
    return installed


def backfill_module_01_sources(backup_root: Path) -> list[dict]:
    """Copy published MDX bodies into empty Linefolders module-01 notes (parity, not invention)."""
    docs = _ROOT / "src" / "content" / "docs"
    results: list[dict] = []
    cm = load_content_map()
    for slug in MODULE_01_PLACEHOLDERS:
        entry = next(e for e in cm.trackable_lesson_entries() if e.slug == slug)
        mdx = docs / entry.raw["destination_mdx"]
        src_rel = entry.raw.get("source_markdown", "notes/lecture-notes.md")
        src = _LINEFOLDERS / entry.raw["source_directory"] / src_rel
        if not mdx.is_file():
            results.append({"lesson_id": slug, "status": "skipped", "reason": "missing mdx"})
            continue
        raw = mdx.read_text(encoding="utf-8")
        _, body = _split_mdx(raw)
        body = re.sub(r"^import .+\n", "", body, flags=re.MULTILINE).strip() + "\n"
        if src.is_file() and len(src.read_text(encoding="utf-8").strip()) > 80:
            results.append({"lesson_id": slug, "status": "skipped", "reason": "source_not_empty"})
            continue
        _backup_file(src, backup_root)
        src.parent.mkdir(parents=True, exist_ok=True)
        src.write_text(body, encoding="utf-8")
        results.append(
            {
                "lesson_id": slug,
                "status": "backfilled",
                "linefolders_path": str(src.relative_to(_LINEFOLDERS)).replace("\\", "/"),
                "sha256": _sha256_file(src),
            }
        )
    return results


def copy_historical_staging(backup_root: Path) -> list[dict]:
    hist = json.loads((_AUDIT / "remaining-29-historical-file-decisions.json").read_text(encoding="utf-8"))
    copied: list[dict] = []
    for row in hist.get("historical_files", []):
        if row.get("already_preserved_in_linefolders"):
            copied.append({"obsidian_path": row["obsidian_path"], "status": "archive_only"})
            continue
        if row.get("reconciliation_class") == "requires_manual_review":
            copied.append({"obsidian_path": row["obsidian_path"], "status": "manual_review"})
            continue
        staging = _ROOT / row.get("staging_copy", "")
        candidates = row.get("linefolders_candidates") or []
        if not staging.is_file() or not candidates:
            copied.append({"obsidian_path": row["obsidian_path"], "status": "skipped"})
            continue
        dest = _LINEFOLDERS / candidates[0].replace("\\", "/")
        _backup_file(dest, backup_root)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(staging, dest)
        copied.append(
            {
                "obsidian_path": row["obsidian_path"],
                "status": "copied",
                "destination": str(dest.relative_to(_LINEFOLDERS)).replace("\\", "/"),
            }
        )
    return copied


def main() -> int:
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_root = _AUDIT / f"linefolders-backup-{ts}"
    backup_root.mkdir(parents=True, exist_ok=True)

    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "backup_root": str(backup_root),
        "batch_b_installs": install_batch_b_merges(backup_root),
        "module_01_backfill": backfill_module_01_sources(backup_root),
        "historical_copies": copy_historical_staging(backup_root),
    }
    out = _AUDIT / "final-content-migration-run.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out}")
    print(f"Backup: {backup_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())