"""Regression tests for Unicode-safe subprocess capture."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[2]
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.subprocess_io import (  # noqa: E402
    CapturedProcess,
    decode_subprocess_bytes,
    run_captured,
)


class TestDecodeSubprocessBytes(unittest.TestCase):
    def test_utf8_arrow_and_math(self) -> None:
        raw = "α → β ∑ ₁".encode("utf-8")
        text, warnings = decode_subprocess_bytes(raw)
        self.assertEqual(text, "α → β ∑ ₁")
        self.assertEqual(warnings, [])

    def test_cp1252_fallback_on_windows_bytes(self) -> None:
        raw = b"Euro \x80 sign"
        text, warnings = decode_subprocess_bytes(raw)
        self.assertTrue(text)
        if sys.platform == "win32":
            self.assertTrue(any("1252" in w for w in warnings))
        else:
            self.assertTrue(warnings)

    def test_invalid_bytes_use_replacement_and_warn(self) -> None:
        raw = b"\x81\x81\x81 not-valid in utf-8 or cp1252"
        text, warnings = decode_subprocess_bytes(raw)
        self.assertIn("\ufffd", text)
        self.assertTrue(any("replacement" in w.lower() for w in warnings))


class TestRunCaptured(unittest.TestCase):
    def test_python_child_unicode_stdout(self) -> None:
        code = (
            "import sys; sys.stdout.buffer.write('λ\\n'.encode('utf-8')); "
            "sys.stdout.buffer.write('→\\n'.encode('utf-8'))"
        )
        proc = run_captured([sys.executable, "-c", code])
        self.assertIsNone(proc.launch_error)
        self.assertEqual(proc.returncode, 0)
        self.assertIn("λ", proc.stdout)
        self.assertIn("→", proc.stdout)
        self.assertFalse(any("replacement" in w.lower() for w in proc.decode_warnings))

    def test_launch_error_reported(self) -> None:
        proc = run_captured(["definitely-not-a-real-command-xyz"])
        self.assertIsNotNone(proc.launch_error)
        self.assertNotEqual(proc.returncode, 0)

    def test_no_text_mode_locale_decode(self) -> None:
        """Ensure we never use locale text mode (would raise on Windows cp1252)."""
        # Byte 0x81 is invalid in cp1252 as sole char but valid as UTF-8 continuation.
        snippet = (
            "import sys; sys.stdout.buffer.write(bytes([0xe2, 0x86, 0x92])); "
            "sys.stdout.buffer.write(b'\\n')"
        )
        proc = run_captured([sys.executable, "-c", snippet])
        self.assertIsNone(proc.launch_error)
        self.assertIn("→", proc.stdout)
        self.assertEqual(proc.returncode, 0)

class TestCapturedProcess(unittest.TestCase):
    def test_failure_reason_launch(self) -> None:
        proc = CapturedProcess(1, "", "", launch_error="boom")
        self.assertIn("launch failed", proc.failure_reason())


if __name__ == "__main__":
    unittest.main()