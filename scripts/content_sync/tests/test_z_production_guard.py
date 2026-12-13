"""Meta-test: full suite must not mutate production synchronization files."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[3]
_RUNNER = Path(__file__).resolve().parent / "run_guarded_suite.py"


class TestProductionGuard(unittest.TestCase):
    def test_guarded_suite_runner(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(_RUNNER)],
            cwd=str(_ROOT / "scripts"),
            capture_output=True,
            text=True,
            timeout=600,
        )
        if proc.returncode != 0:
            self.fail(
                f"run_guarded_suite.py exit {proc.returncode}\n"
                f"stdout:\n{proc.stdout}\nstderr:\n{proc.stderr}"
            )


if __name__ == "__main__":
    unittest.main()