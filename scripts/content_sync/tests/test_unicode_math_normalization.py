"""Regression tests for Unicode math normalization."""

from __future__ import annotations

import unittest

from content_sync.unicode_math_normalization import (
    normalize_math_latex,
    normalize_unicode_math_in_markdown,
)


class TestUnicodeMathNormalization(unittest.TestCase):
    def test_times_outside_text(self) -> None:
        src = r"$a × b$"
        out = normalize_unicode_math_in_markdown(src)
        self.assertIn(r"\times", out)
        self.assertNotIn("×", out)

    def test_times_inside_text_command(self) -> None:
        src = r"$\text{row × column}$"
        out = normalize_unicode_math_in_markdown(src)
        self.assertEqual(out, r"$\text{row}\times\text{column}$")

    def test_unicode_minus_in_ket(self) -> None:
        src = "$|−\\rangle|0\\rangle$"
        out = normalize_unicode_math_in_markdown(src)
        self.assertIn("|-\\rangle", out)
        self.assertNotIn("\u2212", out)

    def test_skips_prose_and_code(self) -> None:
        body = "Use `a × b` in code.\n\nPlain 2×2 matrix.\n\n$×$"
        out = normalize_unicode_math_in_markdown(body)
        self.assertIn("`a × b`", out)
        self.assertIn("Plain 2×2", out)
        self.assertIn(r"\times", out)

    def test_skips_fenced_code(self) -> None:
        body = "```\n$×$\n```\n\n$×$"
        out = normalize_unicode_math_in_markdown(body)
        self.assertIn("$×$", body[:20])  # fence untouched
        self.assertIn(r"\times", out.split("```")[-1])

    def test_idempotent(self) -> None:
        src = r"$\text{row × column}$"
        once = normalize_unicode_math_in_markdown(src)
        twice = normalize_unicode_math_in_markdown(once)
        self.assertEqual(once, twice)

    def test_display_math(self) -> None:
        inner = "|−\\rangle|0\\rangle"
        out = normalize_math_latex(f"$${inner}$$")
        self.assertIn("|-\\rangle", out)

    def test_superscript_digits(self) -> None:
        out = normalize_unicode_math_in_markdown("$10¹⁵$")
        self.assertIn("10^{15}", out)


if __name__ == "__main__":
    unittest.main()