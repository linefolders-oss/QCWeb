"""Phase 7 content registry tests."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[2]
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.content_registry import (
    ContentRegistryError,
    load_registry,
    register_published_lesson,
    registration_from_entry,
    snapshot_registry,
    restore_registry_snapshot,
    unregister_lesson,
)
from content_sync.mapping import ContentMapEntry


class TestContentRegistry(unittest.TestCase):
    def test_register_after_publish_only_pattern(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = Path(tmp) / "registered_content_map.json"
            entry = ContentMapEntry(
                raw={
                    "slug": "quantum-mechanics/module-10-future/lesson-a",
                    "destination_mdx": "quantum-mechanics/module-10-future/lesson-a.mdx",
                    "source_directory": "ClassNotes/10 Future/01 Lesson",
                    "source_markdown": "notes/lecture-notes.md",
                    "module": 10,
                    "title": "Lesson A",
                    "conversion_profile": "qm_lesson",
                }
            )
            rec = registration_from_entry(entry, sidebar_order=1)
            register_published_lesson(rec, registry_path=reg)
            data = load_registry(reg)
            self.assertEqual(len(data["entries"]), 1)
            snap = snapshot_registry(reg)
            register_published_lesson(rec, registry_path=reg)
            self.assertEqual(len(load_registry(reg)["entries"]), 1)
            unregister_lesson(rec["slug"], registry_path=reg)
            self.assertEqual(load_registry(reg)["entries"], [])

    def test_destination_collision_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = Path(tmp) / "registered_content_map.json"
            register_published_lesson(
                {"slug": "a/b", "destination_mdx": "x/y.mdx"},
                registry_path=reg,
            )
            with self.assertRaises(ContentRegistryError):
                register_published_lesson(
                    {"slug": "a/b", "destination_mdx": "other.mdx"},
                    registry_path=reg,
                )

    def test_registry_rollback_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = Path(tmp) / "registered_content_map.json"
            snap = snapshot_registry(reg)
            register_published_lesson({"slug": "x", "destination_mdx": "x.mdx"}, registry_path=reg)
            restore_registry_snapshot(snap, reg)
            self.assertEqual(load_registry(reg)["entries"], [])