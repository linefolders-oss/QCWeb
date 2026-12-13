#!/usr/bin/env python3
"""Run content_sync tests and assert production sync paths are unchanged."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

_TESTS_DIR = Path(__file__).resolve().parent
_SCRIPTS = _TESTS_DIR.parents[1]
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.tests.production_inventory import (
    capture_production_inventory,
    diff_inventories,
    write_inventory,
)

GUARD_MODULE = "test_z_production_guard.py"


def build_suite() -> unittest.TestSuite:
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for path in sorted(_TESTS_DIR.glob("test_*.py")):
        if path.name == GUARD_MODULE:
            continue
        mod = path.stem
        imported = __import__(f"content_sync.tests.{mod}", fromlist=[mod])
        suite.addTests(loader.loadTestsFromModule(imported))
    return suite


def main() -> int:
    before = capture_production_inventory()
    write_inventory(_TESTS_DIR / "_guard_before.json", before)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(build_suite())
    after = capture_production_inventory()
    write_inventory(_TESTS_DIR / "_guard_after.json", after)
    issues = diff_inventories(before, after)
    if issues:
        print("Production inventory drift:", file=sys.stderr)
        for line in issues:
            print(f"  - {line}", file=sys.stderr)
        return 3
    if not result.wasSuccessful():
        return 1
    print("Guarded suite passed with zero production inventory drift.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())