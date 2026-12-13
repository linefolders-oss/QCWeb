#!/usr/bin/env python3
"""
Prepare Obsidian directory backup (does not run without explicit --execute).

Default: dry-run manifest + instructions only. Never overwrites an existing archive.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import tarfile
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_SOURCE = Path(r"C:\Personal\QuantumMechanics\Obsidian")
DEFAULT_ARCHIVE_ROOT = Path(r"C:\Personal\QuantumMechanics\Archive")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def count_files(root: Path) -> int:
    n = 0
    for p in root.rglob("*"):
        if p.is_file():
            n += 1
    return n


def main() -> int:
    parser = argparse.ArgumentParser(description="Obsidian backup utility (safe defaults).")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--archive-root", type=Path, default=DEFAULT_ARCHIVE_ROOT)
    parser.add_argument("--execute", action="store_true", help="Create archive (never overwrite).")
    parser.add_argument("--manifest-out", type=Path, default=Path("docs/audit/obsidian-backup-plan.json"))
    args = parser.parse_args()

    if not args.source.is_dir():
        print(f"Source missing: {args.source}")
        return 4

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    archive_name = f"Obsidian-backup-{stamp}.tar.gz"
    archive_path = args.archive_root / archive_name
    file_count = count_files(args.source)

    plan = {
        "source": str(args.source),
        "archive_root": str(args.archive_root),
        "proposed_archive": str(archive_path),
        "file_count_estimate": file_count,
        "execute_requested": args.execute,
        "procedure": [
            f"1. Ensure {args.archive_root} exists and has free space.",
            f"2. Run: python scripts/audit/obsidian_backup.py --execute",
            "3. Verify manifest checksum matches archive.",
            f"4. Restore: tar -xzf archive -C <target>",
        ],
        "integrity": "SHA-256 of archive recorded in manifest after --execute",
        "never_overwrite": True,
    }

    if args.execute:
        if archive_path.exists():
            print(f"Refusing to overwrite existing archive: {archive_path}")
            return 3
        args.archive_root.mkdir(parents=True, exist_ok=True)
        with tarfile.open(archive_path, "w:gz") as tar:
            tar.add(args.source, arcname=args.source.name)
        plan["archive_sha256"] = sha256_file(archive_path)
        plan["archive_bytes"] = archive_path.stat().st_size
        print(f"Created {archive_path}")
        print(f"SHA-256: {plan['archive_sha256']}")
    else:
        print("Dry-run only. Use --execute to create archive (will not overwrite).")

    args.manifest_out.parent.mkdir(parents=True, exist_ok=True)
    args.manifest_out.write_text(json.dumps(plan, indent=2) + "\n", encoding="utf-8")
    print(f"Plan written: {args.manifest_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())