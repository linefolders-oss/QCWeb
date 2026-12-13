"""Copy 01-Vectors images and animations from legacy → public (embed script patched).

Legacy archive is read-only. Does not modify Obsidian source files.

Usage:
  python scripts/sync-01-vectors-assets.py

Equivalent to chapter 01 portion of:
  python scripts/migrate-essence-chapter.py --sync-assets
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

import argparse

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.assets import copy_and_patch_html
from content_sync.cli_bootstrap import add_source_root_argument, apply_source_root_from_args
from content_sync.migration_paths import essence_root, set_migration_source_root
from content_sync.write_guard import exit_if_write_blocked

PUBLIC = (
    Path(__file__).resolve().parent.parent
    / "public/basic-mathematics/essence-linear-algebra/01-vectors"
)


def main() -> int:
    parser = argparse.ArgumentParser()
    add_source_root_argument(parser)
    args = parser.parse_args()
    apply_source_root_from_args(args)
    exit_if_write_blocked()
    legacy = essence_root() / "01-Vectors"
    for sub in ("images", "animations"):
        src_dir = legacy / sub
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