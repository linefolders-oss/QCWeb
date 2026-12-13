"""Shared CLI helpers for migration scripts."""

from __future__ import annotations

import argparse
from pathlib import Path

from content_sync.migration_paths import set_migration_source_root


def add_source_root_argument(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--source-root",
        dest="source_root",
        help="Override QM content source root (Linefolders).",
    )


def apply_source_root_from_args(args: argparse.Namespace) -> Path | None:
    root = getattr(args, "source_root", None)
    set_migration_source_root(root)
    return root