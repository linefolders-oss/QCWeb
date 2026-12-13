"""Ensure fixture tests never mutate production registry or sync state files."""

from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import unittest
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
_SCRIPTS = _ROOT / "scripts"
_REGISTRY = _SCRIPTS / "content_sync" / "registered_content_map.json"
_STATE = _SCRIPTS / "content_sync" / "sync_state.json"
_ENV_REGISTRY = "QM_CONTENT_REGISTRY_PATH"
_ENV_STATE = "QM_CONTENT_SYNC_STATE_PATH"


def _sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


class TestProductionStateIsolation(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.before_registry = _sha256_file(_REGISTRY)
        cls.before_state = _sha256_file(_STATE)

    @classmethod
    def tearDownClass(cls) -> None:
        after_registry = _sha256_file(_REGISTRY)
        after_state = _sha256_file(_STATE)
        self = cls()
        self.assertEqual(after_registry, cls.before_registry, "registered_content_map.json changed on disk")
        self.assertEqual(after_state, cls.before_state, "sync_state.json changed on disk")

    def test_paths_resolve_to_overrides(self) -> None:
        from content_sync.paths import resolve_registry_path, resolve_sync_state_path

        custom_reg = Path(os.environ.get("TEMP", "/tmp")) / "qm-test-reg.json"
        custom_state = Path(os.environ.get("TEMP", "/tmp")) / "qm-test-state.json"
        os.environ[_ENV_REGISTRY] = str(custom_reg)
        os.environ[_ENV_STATE] = str(custom_state)
        try:
            self.assertEqual(resolve_registry_path(), custom_reg)
            self.assertEqual(resolve_sync_state_path(), custom_state)
        finally:
            os.environ.pop(_ENV_REGISTRY, None)
            os.environ.pop(_ENV_STATE, None)

    def test_end_to_end_subprocess_uses_isolated_registry_env(self) -> None:
        """Run module-10 fixture; production registry/state must stay identical."""
        from content_sync.tests.production_inventory import capture_production_inventory, diff_inventories

        before = capture_production_inventory()
        env = os.environ.copy()
        env[_ENV_REGISTRY] = str(Path(env.get("TEMP", "/tmp")) / "qm-isolated-registry.json")
        env[_ENV_STATE] = str(Path(env.get("TEMP", "/tmp")) / "qm-isolated-state.json")
        cmd = [
            sys.executable,
            "-m",
            "unittest",
            "content_sync.tests.test_sync.TestIncrementalSync.test_end_to_end_fixture_module_10",
            "-v",
        ]
        proc = subprocess.run(
            cmd,
            cwd=str(_SCRIPTS),
            env=env,
            capture_output=True,
            text=True,
            timeout=120,
        )
        if proc.returncode != 0:
            self.fail(f"fixture subprocess failed:\n{proc.stdout}\n{proc.stderr}")
        issues = diff_inventories(before, capture_production_inventory())
        self.assertEqual(issues, [], "\n".join(issues))