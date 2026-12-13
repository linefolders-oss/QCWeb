"""Unit tests for ContentSync launcher helpers (no production apply)."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

_LAUNCHER = Path(__file__).resolve().parents[1]
import sys

if str(_LAUNCHER) not in sys.path:
    sys.path.insert(0, str(_LAUNCHER))

from helpers import (  # noqa: E402
    plan_storage_dir,
    scope_to_sync_argv,
    unique_plan_path,
    validate_module_number,
)


class TestContentSyncMenuHelpers(unittest.TestCase):
    def test_scope_argv_all(self) -> None:
        self.assertEqual(scope_to_sync_argv({"all": True}), ["--all"])

    def test_scope_argv_module(self) -> None:
        self.assertEqual(scope_to_sync_argv({"module": 9}), ["--module", "9"])

    def test_scope_argv_lesson(self) -> None:
        self.assertEqual(
            scope_to_sync_argv({"lesson": "quantum-mechanics/module-01/a"}),
            ["--lesson", "quantum-mechanics/module-01/a"],
        )

    def test_scope_argv_new_only(self) -> None:
        self.assertEqual(scope_to_sync_argv({"new_only": True}), ["--new-only"])

    def test_validate_module(self) -> None:
        by_number = {1: [], 9: []}
        self.assertEqual(validate_module_number("09", by_number), 9)
        self.assertIsNone(validate_module_number("99", by_number))
        self.assertIsNone(validate_module_number("ab", by_number))

    def test_plan_paths_under_local(self) -> None:
        root = plan_storage_dir().resolve()
        docs = (root.parents[2] / "src" / "content" / "docs").resolve()
        public = (root.parents[2] / "public").resolve()
        path = unique_plan_path("test")
        self.assertTrue(str(path).startswith(str(root)))
        self.assertFalse(str(path).startswith(str(docs)))
        self.assertFalse(str(path).startswith(str(public)))
        self.assertEqual(path.suffix, ".json")

    def test_menu_script_imports(self) -> None:
        menu_path = _LAUNCHER / "content_sync_menu.py"
        text = menu_path.read_text(encoding="utf-8")
        self.assertIn("PUBLISH", text)
        self.assertIn("INIT-BASELINE", text)
        self.assertIn("CATALOG-APPLY", text)


class TestDashboardShape(unittest.TestCase):
    def test_build_dashboard_keys(self) -> None:
        from helpers import build_dashboard

        d = build_dashboard()
        for key in (
            "git_branch",
            "source_available",
            "baseline_exists",
            "published_lessons",
            "published_modules",
            "protected_lessons",
            "supabase_status",
        ):
            self.assertIn(key, d)
        self.assertEqual(d["supabase_status"], "Not checked")


if __name__ == "__main__":
    unittest.main()