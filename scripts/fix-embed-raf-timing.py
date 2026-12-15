#!/usr/bin/env python3
"""Fix demos that set animation start with performance.now() but read rAF's `now` argument."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"

# One-line / minified handlers: function tick(now){ ... (now-start)
FUNC_RE = re.compile(
    r"function\s+(?P<name>\w+)\(\s*now\s*\)\s*\{",
)


def patch_text(text: str) -> tuple[str, int]:
    if "performance.now()" not in text:
        return text, 0
    count = 0

    def repl(m: re.Match[str]) -> str:
        nonlocal count
        # Avoid double-patching.
        start = m.end()
        snippet = text[start : start + 80]
        if "const now = performance.now()" in snippet:
            return m.group(0)
        count += 1
        return f"function {m.group('name')}() {{const now = performance.now();"

    new_text = FUNC_RE.sub(repl, text)
    return new_text, count


def main() -> None:
    total = 0
    for path in sorted(PUBLIC.rglob("*.html")):
        raw = path.read_text(encoding="utf-8")
        new, n = patch_text(raw)
        if n and new != raw:
            path.write_text(new, encoding="utf-8", newline="\n")
            print(f"{path.relative_to(ROOT)} ({n} fn)")
            total += n
    print(f"Patched {total} animation loop(s)")


if __name__ == "__main__":
    main()