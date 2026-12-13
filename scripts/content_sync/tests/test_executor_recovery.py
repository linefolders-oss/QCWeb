"""Executor partial-failure and rollback behaviour."""

from __future__ import annotations

import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[2]
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.config import ENV_SOURCE_ROOT
from content_sync.content_registry import load_registry
from content_sync.sync_executor import SyncApplyError, apply_sync_plan, rollback_from_journal
from content_sync.sync_planner import SyncOpType, SyncOperation, SyncPlan
from content_sync.sync_state import empty_state, LessonSyncRecord, save_sync_state


class TestExecutorRecovery(unittest.TestCase):
    def test_failure_restores_mdx_from_backup(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            site = root / "site"
            docs = site / "src/content/docs/qm/lesson.mdx"
            docs.parent.mkdir(parents=True)
            original = "---\ntitle: T\n---\n\n# Original\n"
            docs.write_text(original, encoding="utf-8")
            backup = site / ".sync_backups" / "qm__lesson.mdx"
            backup.parent.mkdir(parents=True)
            shutil.copy2(docs, backup)
            docs.write_text("---\ntitle: T\n---\n\n# Partial\n", encoding="utf-8")
            journal = [{"path": "src/content/docs/qm/lesson.mdx", "backup": str(backup)}]
            rollback_from_journal(site, journal, site / ".sync_backups")
            self.assertIn("Original", docs.read_text(encoding="utf-8"))

    def test_source_hash_mismatch_blocks_apply(self) -> None:
        from unittest.mock import MagicMock, patch

        from content_sync.mapping import ContentMapEntry

        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp) / "site"
            (site / "src/content/docs").mkdir(parents=True)
            state = empty_state()
            slug = "qm/lesson"
            state.lessons[slug] = LessonSyncRecord(
                lesson_id=slug, destination_mdx="qm/lesson.mdx"
            )
            state_path = Path(tmp) / "state.json"
            save_sync_state(state, state_path)
            src = Path(tmp) / "notes.md"
            src.write_text("# x\n", encoding="utf-8")
            entry = ContentMapEntry(
                raw={
                    "slug": slug,
                    "conversion_profile": "qm_classnotes",
                    "source_directory": "ClassNotes/01",
                    "source_markdown": "notes.md",
                    "destination_mdx": "qm/lesson.mdx",
                    "destination_assets": "qm/assets",
                    "title": "L",
                }
            )
            cm = MagicMock()
            cm.by_slug.return_value = {slug: entry}
            plan = SyncPlan(
                operations=[
                    SyncOperation(
                        SyncOpType.UPDATE,
                        lesson_id=slug,
                        source_sha256="deadbeef",
                        prepared_sha256="a",
                    )
                ]
            )
            with patch("content_sync.sync_executor.load_content_map", return_value=cm):
                with patch.object(entry, "source_markdown_path", return_value=src):
                    with patch(
                        "content_sync.sync_executor.sha256_file",
                        return_value="livehash",
                    ):
                        with patch(
                            "content_sync.sync_executor._convert_entry_body",
                            return_value=("body", []),
                        ):
                            with self.assertRaises(SyncApplyError):
                                apply_sync_plan(
                                    plan,
                                    project_root=site,
                                    apply=True,
                                    state_path=state_path,
                                )
