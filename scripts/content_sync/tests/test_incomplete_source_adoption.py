"""Regression tests: hash-bound initial adoption of empty_source / partial_source lessons."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[2]
_ROOT = _SCRIPTS.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.config import ENV_SOURCE_ROOT, get_source_config  # noqa: E402
from content_sync.mapping import load_content_map  # noqa: E402
from content_sync.paths import ENV_SYNC_RESOLUTIONS_PATH, ENV_SYNC_STATE_PATH  # noqa: E402
from content_sync.sync_baseline import CLASS_EMPTY_SOURCE, CLASS_SOURCE_MANAGED, build_baseline_state  # noqa: E402
from content_sync.sync_executor import apply_sync_plan  # noqa: E402
from content_sync.sync_planner import SyncOpType, build_sync_plan  # noqa: E402
from content_sync.sync_state import load_sync_state, save_sync_state  # noqa: E402

LESSON_ID = "quantum-mechanics/module-01-pre-course/04-matrices"
LF_ROOT_REAL = Path(r"C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics")


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _entry():
    return next(e for e in load_content_map().trackable_lesson_entries() if e.slug == LESSON_ID)


def _available() -> bool:
    try:
        e = _entry()
    except StopIteration:
        return False
    src = LF_ROOT_REAL / e.raw["source_directory"] / e.raw["source_markdown"]
    return e.destination_mdx_path(_ROOT).is_file() and src.is_file() and src.stat().st_size > 0


@unittest.skipUnless(_available(), "module 01 Linefolders note + published MDX required")
class TestIncompleteSourceAdoption(unittest.TestCase):
    def setUp(self) -> None:
        tmp = Path(tempfile.mkdtemp(prefix="qm-incomplete-"))
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        entry = _entry()
        lf_root = tmp / "linefolders"
        src = lf_root / entry.raw["source_directory"] / entry.raw["source_markdown"]
        src.parent.mkdir(parents=True)
        shutil.copy2(LF_ROOT_REAL / entry.raw["source_directory"] / entry.raw["source_markdown"], src)
        for d in ("ClassNotes", "MyNotes", "embed"):
            (lf_root / d).mkdir(parents=True, exist_ok=True)
        self.site = tmp / "site"
        self.dest = self.site / "src" / "content" / "docs" / entry.raw["destination_mdx"]
        self.dest.parent.mkdir(parents=True)
        shutil.copy2(entry.destination_mdx_path(_ROOT), self.dest)
        (self.site / "public").mkdir(parents=True)

        self.state_path = tmp / "sync_state.json"
        self.res_path = tmp / "sync_resolutions.json"
        for key, val in (
            (ENV_SOURCE_ROOT, lf_root),
            (ENV_SYNC_STATE_PATH, self.state_path),
            (ENV_SYNC_RESOLUTIONS_PATH, self.res_path),
        ):
            os.environ[key] = str(val)
            self.addCleanup(os.environ.pop, key, None)

        self.cfg = get_source_config()
        state, _, _ = build_baseline_state(self.cfg, project_root=self.site)
        save_sync_state(state, self.state_path)
        self.src = src
        self.assertEqual(load_sync_state(self.state_path).lessons[LESSON_ID].classification, CLASS_EMPTY_SOURCE)

    def _write_resolution(self, **hashes) -> None:
        row = {"lesson_id": LESSON_ID, "decision": "adopt_source", **hashes}
        self.res_path.write_text(json.dumps({"resolutions": [row]}), encoding="utf-8")

    def _op(self):
        plan = build_sync_plan(
            self.cfg, project_root=self.site, state=load_sync_state(self.state_path), lesson=LESSON_ID
        )
        return plan, next(o for o in plan.operations if o.lesson_id == LESSON_ID)

    def test_protected_without_resolution(self) -> None:
        self.res_path.write_text(json.dumps({"resolutions": []}), encoding="utf-8")
        _, op = self._op()
        self.assertEqual(op.op_type, SyncOpType.PROTECTED)

    def test_protected_when_resolution_not_bound_to_both_hashes(self) -> None:
        self._write_resolution(source_sha256=_sha(self.src))
        _, op = self._op()
        self.assertEqual(op.op_type, SyncOpType.PROTECTED)

    def test_protected_when_source_changed_after_resolution(self) -> None:
        self._write_resolution(source_sha256=_sha(self.src), destination_sha256=_sha(self.dest))
        self.src.write_text(self.src.read_text(encoding="utf-8") + "\nLater edit.\n", encoding="utf-8")
        _, op = self._op()
        self.assertEqual(op.op_type, SyncOpType.PROTECTED)

    def test_hash_bound_resolution_adopts_and_becomes_source_managed(self) -> None:
        self._write_resolution(source_sha256=_sha(self.src), destination_sha256=_sha(self.dest))
        plan, op = self._op()
        self.assertEqual(op.op_type, SyncOpType.UPDATE)
        self.assertEqual(op.reason, "initial_adopt_source")
        before = self.dest.read_text(encoding="utf-8").split("---", 2)[2].strip()

        apply_sync_plan(plan, project_root=self.site, apply=True, state_path=self.state_path)
        rec = load_sync_state(self.state_path).lessons[LESSON_ID]
        self.assertEqual(rec.classification, CLASS_SOURCE_MANAGED)
        self.assertTrue(rec.adoption_resolution_digest)
        self.assertEqual(self.dest.read_text(encoding="utf-8").split("---", 2)[2].strip(), before)

        _, op2 = self._op()
        self.assertEqual(op2.op_type, SyncOpType.SKIP_UNCHANGED, op2.reason)


if __name__ == "__main__":
    unittest.main()
