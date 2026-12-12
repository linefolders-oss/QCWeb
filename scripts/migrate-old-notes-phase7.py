"""
Phase 7 — Old Quantum Mechanics Notes: copy supplementary images from legacy archive.

Reads only from:
  C:\\Personal\\QuantumMechanics\\Obsidian\\MyLearningNotes\\03-Quantum-Mechanics-Old-Notes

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

LEGACY = Path(
    r"C:\Personal\QuantumMechanics\Obsidian\MyLearningNotes\03-Quantum-Mechanics-Old-Notes"
)
LEGACY_IMAGES = LEGACY / "MarkdownNotes" / "assets" / "images"
PROJECT = Path(__file__).resolve().parent.parent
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
        src = LEGACY_IMAGES / name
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
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    updated = sync_images(dry_run=args.dry_run)
    if args.dry_run:
        print(f"Would copy or refresh {len(updated)} image(s).")
    else:
        print(f"Synced {len(updated)} image(s) to {PUBLIC_IMAGES.relative_to(PROJECT)}.")
    print(f"Expected {len(IMAGE_NAMES)} supplementary images.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())