"""Verify QM LessonEmbed paths (subset). Prefer: python scripts/verify-lesson-embed-paths.py"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
PUBLIC = PROJECT / "public"
DOCS = PROJECT / "src/content/docs/quantum-mechanics"
SRC_RE = re.compile(r'src="(/quantum-mechanics/[^"?]+)')


def main() -> int:
    missing: list[tuple[str, str]] = []
    embed_count = 0
    for mdx in sorted(DOCS.rglob("*.mdx")):
        text = mdx.read_text(encoding="utf-8")
        embed_count += text.count("<LessonEmbed")
        for m in SRC_RE.finditer(text):
            url_path = m.group(1)
            rel = url_path.lstrip("/")
            file_path = PUBLIC / Path(rel)
            if not file_path.is_file():
                missing.append((mdx.relative_to(DOCS).as_posix(), url_path))

    if missing:
        print("Missing public assets for LessonEmbed src:", file=sys.stderr)
        for name, path in missing:
            print(f"  {name}: {path}", file=sys.stderr)
        return 1

    print(f"OK: {embed_count} LessonEmbed components, all src paths exist under public/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())