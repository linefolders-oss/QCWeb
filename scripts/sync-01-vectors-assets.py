"""Copy 01-Vectors images and animations from legacy → public (embed script patched).

Legacy archive is read-only. Does not modify Obsidian source files.

Usage:
  python scripts/sync-01-vectors-assets.py

Equivalent to chapter 01 portion of:
  python scripts/migrate-essence-chapter.py --sync-assets
"""
from __future__ import annotations

import importlib.util
import shutil
import sys
from pathlib import Path

LEGACY = Path(
    r"C:\Personal\QuantumMechanics\Obsidian\MyLearningNotes"
    r"\01-Basic-Mathematics\Essence of linear algebra\01-Vectors"
)
PUBLIC = (
    Path(__file__).resolve().parent.parent
    / "public/basic-mathematics/essence-linear-algebra/01-vectors"
)


def load_copy_and_patch():
    path = Path(__file__).parent / "migrate-essence-chapter.py"
    spec = importlib.util.spec_from_file_location("migrate_ela", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.copy_and_patch_html


def main() -> int:
    copy_and_patch_html = load_copy_and_patch()
    for sub in ("images", "animations"):
        src_dir = LEGACY / sub
        dest_dir = PUBLIC / sub
        dest_dir.mkdir(parents=True, exist_ok=True)
        for f in sorted(src_dir.glob("*")):
            if f.is_file():
                if sub == "animations" and f.suffix.lower() == ".html":
                    copy_and_patch_html(f, dest_dir / f.name)
                    print(f"  patched {f.name}")
                else:
                    shutil.copy2(f, dest_dir / f.name)
                    print(f"  copied {f.name}")
    return 0


if __name__ == "__main__":
    print(f"Sync {LEGACY} → {PUBLIC}")
    raise SystemExit(main())