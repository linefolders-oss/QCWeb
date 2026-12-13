#!/usr/bin/env python3
"""Coordinated read-only learning workflow (discovery, plan, navigation, status)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.cli_bootstrap import add_source_root_argument, apply_source_root_from_args  # noqa: E402
from content_sync.workflow_status import learning_workflow_status, print_learning_report  # noqa: E402

_PROJECT = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description="Coordinated content learning workflow (read-only).")
    add_source_root_argument(parser)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    apply_source_root_from_args(args)
    status = learning_workflow_status(project_root=_PROJECT)
    if args.json:
        print(json.dumps(status, indent=2))
    else:
        print_learning_report(status)
    return 2 if status.get("blocking") else 0


if __name__ == "__main__":
    raise SystemExit(main())