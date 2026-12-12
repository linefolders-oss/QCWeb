"""One-off transform: legacy notes.md → Starlight MDX (run from project root)."""
import re
from pathlib import Path

SRC = Path(
    r"C:\Personal\QuantumMechanics\Obsidian\MyLearningNotes"
    r"\01-Basic-Mathematics\Essence of linear algebra\01-Vectors\notes\notes.md"
)
OUT = Path(__file__).resolve().parent.parent / "src/content/docs/basic-mathematics/essence-linear-algebra/01-vectors.mdx"
ANIM_BASE = "/basic-mathematics/essence-linear-algebra/01-vectors/animations"


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    text = text.replace(
        "../images/",
        "/basic-mathematics/essence-linear-algebra/01-vectors/images/",
    )

    def replace_block(m: re.Match[str]) -> str:
        title = m.group("title")
        file = m.group("file")
        num = re.search(r"animation-(\d+)", file).group(1)
        heights = {"01": 560, "02": 620, "03": 580}
        h = heights.get(num, 520)
        return (
            f'<LessonEmbed\n'
            f'  src="{ANIM_BASE}/{file}"\n'
            f'  title="{title}"\n'
            f"  minHeight={{{h}}}\n"
            f"/>"
        )

    pattern = re.compile(
        r"<p><strong>Interactive:</strong>.*?</p>\s*"
        r'<iframe data-qm-embed[^>]*\s+src="\.\./animations/(?P<file>[^"]+)"[^>]*'
        r'title="(?P<title>[^"]+)"[^>]*>.*?</iframe>\s*'
        r'<p><a href="\.\./animations/[^"]+">[^<]+</a>[^<]*</p>',
        re.DOTALL | re.IGNORECASE,
    )
    text, n = pattern.subn(replace_block, text)
    if n != 3:
        raise SystemExit(f"Expected 3 embed replacements, got {n}")

    front = """---
title: 01 — Vectors
description: Essence of Linear Algebra — Chapter 1. Coordinates, vector addition, scalar multiplication, and interactive demonstrations.
sidebar:
  order: 2
---

import LessonEmbed from '../../../../components/LessonEmbed.astro';

"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(front + text, encoding="utf-8")
    sections = len(re.findall(r"^## ", text, re.M))
    print(f"Wrote {OUT} ({OUT.stat().st_size} bytes), embeds={n}, sections={sections}")


if __name__ == "__main__":
    main()