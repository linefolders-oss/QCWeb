"""
Migrate QC course module 04 — QC Foundations Continued.

Usage:
  python scripts/migrate-qm-module-04.py
  python scripts/migrate-qm-module-04.py --force
  python scripts/migrate-qm-module-04.py --sync-assets
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.cli_bootstrap import add_source_root_argument, apply_source_root_from_args
from content_sync.migration_paths import module_dir
from content_sync.write_guard import exit_if_write_blocked

PROJECT = Path(__file__).resolve().parent.parent
DOCS = PROJECT / "src/content/docs/quantum-mechanics/module-04-qc-foundations-continued"
PUBLIC = PROJECT / "public/quantum-mechanics/module-04-qc-foundations-continued"
URL = "/quantum-mechanics/module-04-qc-foundations-continued"
DOWNLOADS = PROJECT / "public/downloads/quantum-mechanics/module-04"


def load_migrate_qm():
    path = Path(__file__).parent / "migrate-qm-modules-01-03.py"
    spec = importlib.util.spec_from_file_location("migrate_qm", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sync_lesson_assets(legacy_lesson_dir: Path, public_root: Path, mq) -> dict:
    """Copy lesson assets/ (non-Python) and patch HTML embed scripts."""
    assets_src = legacy_lesson_dir / "assets"
    assets_dest = public_root / "assets"
    stats = {"binaries": 0, "html": 0}
    if not assets_src.is_dir():
        return stats
    assets_dest.mkdir(parents=True, exist_ok=True)
    for f in sorted(assets_src.iterdir()):
        if not f.is_file() or f.suffix.lower() == ".py":
            continue
        dest = assets_dest / f.name
        if f.suffix.lower() == ".html":
            mq.copy_and_patch_html(f, dest)
            stats["html"] += 1
        else:
            shutil.copy2(f, dest)
            stats["binaries"] += 1
    return stats


def sync_module_04_public_assets(mq) -> dict:
    """Copy module 04 lesson assets only (legacy read-only)."""
    report = {"asset_sync": []}
    lessons = [
        "01 Mathematical Foundations Part C",
        "02 QC Foundations Part C",
        "03 Gates Circuits",
    ]
    for folder in lessons:
        legacy_dir = module_dir(4) / folder
        sync = sync_lesson_assets(legacy_dir, PUBLIC, mq)
        report["asset_sync"].append({"lesson": folder, **sync})
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    add_source_root_argument(parser)
    parser.add_argument("--force", action="store_true", help="Overwrite existing MDX")
    parser.add_argument(
        "--sync-assets",
        action="store_true",
        help="Copy public assets and downloads only (no MDX)",
    )
    args = parser.parse_args()
    apply_source_root_from_args(args)

    mq = load_migrate_qm()

    if args.sync_assets:
        exit_if_write_blocked(force=args.force)
        print(json.dumps(sync_module_04_public_assets(mq), indent=2))
        return 0

    exit_if_write_blocked(force=args.force)
    ela = mq.load_ela()

    mq.write_index(
        DOCS / "index.md",
        "Module 04 — QC Foundations Continued",
        "Tensor products, multi-qubit gates, measurement, eigenvalues, and quantum circuits.",
        1,
        f"""Second wave of foundations: multi-qubit math, Born rule and algorithms preview, and gate-based circuits.

## Lessons

- [Mathematical Foundations Part C]({URL}/mathematical-foundations-part-c/) — tensor products, Pauli and CNOT, Bell states, partial measurement, projectors, eigenvalues
- [QC Foundations Part C]({URL}/qc-foundations-part-c/) — Born rule, Bloch sphere, tensor wiring, Deutsch algorithm
- [Gates Circuits]({URL}/gates-circuits/) — oracle model, universal gates, controlled operations, reversible arithmetic
""",
    )

    lessons = [
        (
            "01 Mathematical Foundations Part C",
            "mathematical-foundations-part-c.mdx",
            "Mathematical Foundations Part C",
            "Tensor products, two-qubit states, Pauli-X, CNOT, Bell pairs, partial measurement, and eigenvalues.",
            2,
        ),
        (
            "02 QC Foundations Part C",
            "qc-foundations-part-c.mdx",
            "QC Foundations Part C",
            "Born rule, measurement bases, tensor notation, four-qubit CNOT, Deutsch's algorithm.",
            3,
        ),
        (
            "03 Gates Circuits",
            "gates-circuits.mdx",
            "Gates Circuits",
            "Quantum oracles, circuit model, Pauli and Hadamard gates, phase ladder, controlled gates, and reversible logic.",
            4,
        ),
    ]

    report = {"lessons": [], "asset_sync": []}
    for folder, mdx_name, title, description, order in lessons:
        legacy_dir = module_dir(4) / folder
        sync = sync_lesson_assets(legacy_dir, PUBLIC, mq)
        report["asset_sync"].append({"lesson": folder, **sync})
        r = mq.migrate_notes_lesson(
            legacy_notes=legacy_dir / "Study_Notes.md",
            out_mdx=DOCS / mdx_name,
            legacy_lesson_dir=legacy_dir,
            public_asset_root=PUBLIC,
            public_url_root=URL,
            title=title,
            description=description,
            sidebar_order=order,
            ela=ela,
            force=args.force,
        )
        r["mdx"] = mdx_name
        r["folder"] = folder
        report["lessons"].append(r)

    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())