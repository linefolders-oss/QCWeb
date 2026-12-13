#!/usr/bin/env python3
"""Compare Obsidian vault vs backup archive (paths + SHA-256). Read-only."""

from __future__ import annotations

import argparse
import hashlib
import json
import tarfile
import tempfile
from pathlib import Path

DEFAULT_VAULT = Path(r"C:\Personal\QuantumMechanics\Obsidian")
DEFAULT_ARCHIVE = Path(
    r"C:\Personal\QuantumMechanics\Archive\Obsidian-backup-20261213T074315Z.tar.gz"
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def list_vault_files(vault: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for path in vault.rglob("*"):
        if path.is_file():
            rel = path.relative_to(vault).as_posix()
            out[rel] = sha256_file(path)
    return out


def list_archive_files(archive: Path, extract_root: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    with tarfile.open(archive, "r:gz") as tf:
        tf.extractall(extract_root, filter="data")
    obsidian_root = extract_root / "Obsidian"
    if not obsidian_root.is_dir():
        for child in extract_root.iterdir():
            if child.is_dir():
                obsidian_root = child
                break
    for path in obsidian_root.rglob("*"):
        if path.is_file():
            rel = path.relative_to(obsidian_root).as_posix()
            out[rel] = sha256_file(path)
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Full Obsidian backup verification.")
    parser.add_argument("--vault", type=Path, default=DEFAULT_VAULT)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--json-out", type=Path, default=None)
    args = parser.parse_args()

    if not args.vault.is_dir():
        print(f"Vault not found: {args.vault}")
        return 2
    if not args.archive.is_file():
        print(f"Archive not found: {args.archive}")
        return 2

    live = list_vault_files(args.vault)
    with tempfile.TemporaryDirectory(prefix="qm-obsidian-verify-") as tmp:
        archived = list_archive_files(args.archive, Path(tmp))

    live_set = set(live)
    arch_set = set(archived)
    missing_in_archive = sorted(live_set - arch_set)
    unexpected_in_archive = sorted(arch_set - live_set)
    mismatches = sorted(
        rel for rel in live_set & arch_set if live[rel] != archived[rel]
    )

    report = {
        "vault_files": len(live),
        "archive_files": len(archived),
        "missing_in_archive": missing_in_archive,
        "unexpected_in_archive": unexpected_in_archive,
        "content_mismatches": mismatches,
        "full_match": not (missing_in_archive or unexpected_in_archive or mismatches),
    }
    if args.json_out:
        args.json_out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["full_match"] else 1


if __name__ == "__main__":
    raise SystemExit(main())