"""
Remove obsolete Markdown-preview / Obsidian-era fallback instructions from lesson MDX.
Used by migration scripts and for one-off cleanup: python scripts/strip_obsolete_embed_instructions.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
CONTENT = PROJECT / "src" / "content"

# (pattern, replacement) — applied in order
_SUBS: list[tuple[str, str]] = [
    (r"\*If the frame is empty in Markdown preview[^\n]*\*", ""),
    (r">\s*\*\*Cursor / VS Code preview:\*\*[^\n]+\n+", ""),
    (r" \[Open in a full browser tab\]\([^)]+\) if the embed is cramped\.", ""),
    (r"\*\*\[Open visualization in a full tab\]\([^)]+\)\*\* if the embed is cramped\.", ""),
    (r"^\[Open in a full browser tab\]\([^)]+\) if the embed is cramped\.\s*\n", ""),
    (r" \[[^\]]+\]\([^)]+\) in a full tab if the embed is cramped\.", ""),
    (r"^\[[^\]]+\]\([^)]+\) in a full tab if the embed is cramped\.\s*\n", ""),
    (r" \*\*\[Open in a full tab\]\([^)]+\)\*\* if the embed is cramped\.", ""),
    (r" \[Open in a full tab\]\([^)]+\) if the embed is cramped\.", ""),
    (
        r" If your Markdown preview disables iframes, use the links to open the files directly in a browser\.",
        "",
    ),
    (
        r" If the Markdown viewer blocks iframes, click the links or open the files directly in a browser\.",
        "",
    ),
    (
        r"; if your Markdown viewer blocks iframes, click the link or open the file in your browser\.",
        ".",
    ),
    (
        r" If the inline viewer blocks iframes, open the direct links in Chrome/Edge/Firefox after extracting the ZIP\.",
        "",
    ),
    (r" Every animation has a standalone link because some Markdown viewers block iframes\.", ""),
    (
        r" The embedded previews above are optional; open the direct links if your viewer blocks HTML\.",
        "",
    ),
    (
        r"A Markdown preview may not support embedded HTML, so always use the clickable link\. ",
        "",
    ),
    (
        r"At each \*\*Try the animation\*\* link, open the HTML file in a browser \(no internet is required\)\. ",
        "Use each **Interactive** demonstration on this page (demos work offline). ",
    ),
    (
        r"Every animation opens in a browser without internet access\.",
        "Interactive demonstrations on this page work offline.",
    ),
    (
        r"Open them in a web browser directly from the extracted ZIP\.",
        "Use the embedded interactives on each lesson page.",
    ),
    (
        r"Each file is standalone HTML, CSS and JavaScript; open it directly in a modern browser\. No servers or external libraries are required\.",
        "Each demo is standalone HTML, CSS, and JavaScript with no external libraries; interactives are embedded on this site.",
    ),
    (
        r"\*\*Open the notes\.\*\* Keep the `assets` folder next to this file\. Use \[Study_Notes\.html\]\(Study_Notes\.html\) in a browser for the navigation sidebar\.\s*\n+",
        "",
    ),
    (
        r"When an animation is linked, open that file in any modern browser; it works offline\.",
        "Use the **Interactive** demonstrations embedded on this page; they work offline.",
    ),
    (
        r"then open the linked HTML visualization\.",
        "then use the matching **Interactive** demonstration on this page.",
    ),
    (
        r"When a blue \*\*Try the animation\*\* link appears, open it in your browser\. You can change values, play the demonstration, or advance one step at a time\.",
        "When an **Interactive** demonstration appears below, use its controls to change values, play, or advance one step at a time.",
    ),
    (
        r"When you see an animation link, open it in a browser and use \*\*Step\*\*, \*\*Play\*\*, \*\*Pause\*\*, and \*\*Reset\*\*\.",
        "When an **Interactive** demonstration appears, use **Step**, **Play**, **Pause**, and **Reset**.",
    ),
    (
        r"Then open the linked HTML animation and move the sliders yourself\.",
        "Then use the **Interactive** animation below and move the sliders yourself.",
    ),
    (
        r"Open the linked HTML files in any browser to interact with the geometry\.",
        "Use the **Interactive** demonstrations embedded on this page to explore the geometry.",
    ),
    (
        r" \(or open \[`Summation_Basics\.html`\]\([^)]+\) in a browser\)",
        " (optional combined page: [`Summation_Basics.html`](/basic-mathematics/summation/Summation_Basics.html))",
    ),
]


def strip_obsolete_learner_embed_instructions(text: str) -> str:
    for pattern, repl in _SUBS:
        text = re.sub(pattern, repl, text, flags=re.MULTILINE)
    # Collapse excessive blank lines introduced by removals
    text = re.sub(r"\n{4,}", "\n\n\n", text)
    return text


def clean_mdx_tree(root: Path = CONTENT) -> list[tuple[Path, int]]:
    changed: list[tuple[Path, int]] = []
    for path in sorted(root.rglob("*.mdx")):
        original = path.read_text(encoding="utf-8")
        updated = strip_obsolete_learner_embed_instructions(original)
        if updated != original:
            path.write_text(updated, encoding="utf-8")
            changed.append((path, len(original) - len(updated)))
    return changed


def main() -> int:
    changed = clean_mdx_tree()
    for path, _ in changed:
        print(f"updated: {path.relative_to(PROJECT)}")
    print(f"OK: {len(changed)} MDX file(s) updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())