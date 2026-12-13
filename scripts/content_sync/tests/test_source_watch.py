"""Watch mode unit tests (isolated, preview-only)."""

from __future__ import annotations

import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from content_sync.config import ENV_SOURCE_ROOT
from content_sync.source_watch import _infer_scope, _is_ignored, _scan_signatures, watch_roots


class TestSourceWatch(unittest.TestCase):
    def test_ignore_patterns(self) -> None:
        self.assertTrue(_is_ignored(Path("notes.md.tmp")))
        self.assertTrue(_is_ignored(Path(".git/config")))

    def test_infer_module_scope(self) -> None:
        root = Path("C:/src")
        p = root / "ClassNotes/10 Future Module/01 Lesson/notes/a.md"
        scope = _infer_scope([p], root)
        self.assertEqual(scope.get("module"), 10)

    def test_scan_detects_new_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            notes = root / "ClassNotes/10 X/01 L/notes"
            notes.mkdir(parents=True)
            f = notes / "lecture-notes.md"
            sig1 = _scan_signatures([root / "ClassNotes"])
            f.write_text("# Hi\n", encoding="utf-8")
            sig2 = _scan_signatures([root / "ClassNotes"])
            self.assertNotEqual(sig1, sig2)

    def test_watch_roots_from_fixture(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)
            (src / "ClassNotes").mkdir()
            (src / "BasicMaths").mkdir()
            (src / "MyNotes").mkdir()
            (src / "embed").mkdir()
            os.environ[ENV_SOURCE_ROOT] = str(src)
            try:
                from content_sync.config import get_source_config

                roots = watch_roots(get_source_config())
                self.assertEqual(len(roots), 4)
            finally:
                os.environ.pop(ENV_SOURCE_ROOT, None)