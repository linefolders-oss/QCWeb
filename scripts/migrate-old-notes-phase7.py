"""
Phase 7 — Old Quantum Mechanics Notes: copy supplementary images from legacy archive.

Reads supplementary images from Linefolders:
  MyNotes/MarkdownNotes/assets/images
  (override with --source-root / QM_CONTENT_SOURCE_ROOT)

MDX pages under src/content/docs/quantum-mechanics/supplementary/ are maintained by hand;
this script syncs referenced raster assets into public/.

Usage:
  python scripts/migrate-old-notes-phase7.py
  python scripts/migrate-old-notes-phase7.py --dry-run
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import sys

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.cli_bootstrap import add_source_root_argument
from content_sync.migration_paths import migration_config, set_migration_source_root
from content_sync.write_guard import exit_if_write_blocked

PROJECT = Path(__file__).resolve().parent.parent


def legacy_images_dir() -> Path:
    return migration_config().source.root / "MyNotes" / "MarkdownNotes" / "assets" / "images"
PUBLIC_IMAGES = PROJECT / "public" / "quantum-mechanics" / "supplementary" / "images"

IMAGE_NAMES = [
    "horizontal-vector-v.png",
    "two-dimensional-vector-x.png",
    "unit-circle-vectors.jpg",
    "two-dimensional-complex-vector-space.png",
    "superposition-qubit-state.png",
    "pauli-x-unit-circle.jpg",
    "hadamard-unit-circle.jpg",
    "circuit-xhxhx-from-ket0.png",
    "circuit-xhxhx-from-minus-ket0.png",
]


def sync_images(*, dry_run: bool) -> list[str]:
    copied: list[str] = []
    for name in IMAGE_NAMES:
        src = legacy_images_dir() / name
        dest = PUBLIC_IMAGES / name
        if not src.is_file():
            raise FileNotFoundError(f"Missing legacy image: {src}")
        if dest.is_file() and dest.stat().st_size == src.stat().st_size:
            continue
        if dry_run:
            copied.append(name)
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        copied.append(name)
    return copied


def main() -> int:
    parser = argparse.ArgumentParser()
    add_source_root_argument(parser)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    set_migration_source_root(getattr(args, "source_root", None))
    if not args.dry_run:
        exit_if_write_blocked()
    updated = sync_images(dry_run=args.dry_run)
    if args.dry_run:
        print(f"Would copy or refresh {len(updated)} image(s).")
    else:
        print(f"Synced {len(updated)} image(s) to {PUBLIC_IMAGES.relative_to(PROJECT)}.")
    print(f"Expected {len(IMAGE_NAMES)} supplementary images.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())