"""
Verify LessonEmbed targets and shared embed assets under public/.

Checks:
  - Essence of Linear Algebra (expects 43 LessonEmbed components)
  - Summation and Products
  - Quantum Mechanics (all migrated modules)
  - public/embed/qm-embed-*.js and qm-embed.css
  - MDX src uses root-relative paths without ?embed=1 (LessonEmbed adds embed mode)

Usage:
  python scripts/verify-lesson-embed-paths.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
PUBLIC = PROJECT / "public"
DOCS = PROJECT / "src/content/docs"

ESSENCE_DIR = DOCS / "basic-mathematics/essence-linear-algebra"
ESSENCE_EXPECTED_EMBEDS = 43

SCOPES: list[tuple[str, Path, re.Pattern[str]]] = [
    (
        "essence-linear-algebra",
        ESSENCE_DIR,
        re.compile(r'src="(/basic-mathematics/essence-linear-algebra/[^"?]+)'),
    ),
    (
        "basic-mathematics (summation/products)",
        DOCS / "basic-mathematics",
        re.compile(r'src="(/basic-mathematics/(?!essence-linear-algebra)[^"?]+)'),
    ),
    (
        "quantum-mechanics",
        DOCS / "quantum-mechanics",
        re.compile(r'src="(/quantum-mechanics/[^"?]+)'),
    ),
]

SHARED_EMBED_FILES = (
    "embed/qm-embed-child.js",
    "embed/qm-embed-host.js",
    "embed/qm-embed.css",
)

LESSON_EMBED_BLOCK_RE = re.compile(r"<LessonEmbed[\s\S]*?/>")
BAD_EMBED_SRC_RE = re.compile(r'src="[^"]*\?')


def iter_mdx_files(scope_dir: Path, essence_only: bool = False) -> list[Path]:
    if essence_only:
        return sorted(scope_dir.glob("*.mdx"))
    if scope_dir == DOCS / "basic-mathematics":
        return sorted(
            p
            for p in scope_dir.glob("*.mdx")
            if p.name in ("summation.mdx", "products.mdx")
        )
    return sorted(scope_dir.rglob("*.mdx"))


def main() -> int:
    errors: list[str] = []
    missing: list[tuple[str, str]] = []
    bad_query: list[tuple[str, str]] = []
    totals: dict[str, int] = {}

    for scope_name, scope_dir, path_re in SCOPES:
        if not scope_dir.is_dir():
            errors.append(f"Missing docs directory: {scope_dir}")
            continue
        essence_only = scope_name == "essence-linear-algebra"
        files = iter_mdx_files(scope_dir, essence_only=essence_only)
        embed_count = 0
        for mdx in files:
            text = mdx.read_text(encoding="utf-8")
            if "<LessonEmbed" not in text:
                continue
            embed_count += text.count("<LessonEmbed")
            rel_name = mdx.relative_to(DOCS).as_posix()
            for block in LESSON_EMBED_BLOCK_RE.finditer(text):
                fragment = block.group(0)
                if BAD_EMBED_SRC_RE.search(fragment):
                    bad_query.append((rel_name, fragment.split("\n")[0][:120]))
            for m in path_re.finditer(text):
                url_path = m.group(1)
                if not url_path.startswith("/"):
                    errors.append(f"{rel_name}: non-root-relative src {url_path!r}")
                    continue
                if ".." in url_path:
                    errors.append(f"{rel_name}: path traversal in src {url_path!r}")
                    continue
                file_path = PUBLIC / Path(url_path.lstrip("/"))
                if not file_path.is_file():
                    missing.append((rel_name, url_path))
        totals[scope_name] = embed_count

    if totals.get("essence-linear-algebra", 0) != ESSENCE_EXPECTED_EMBEDS:
        errors.append(
            f"Essence LessonEmbed count {totals.get('essence-linear-algebra', 0)} "
            f"!= expected {ESSENCE_EXPECTED_EMBEDS}"
        )

    for rel in SHARED_EMBED_FILES:
        if not (PUBLIC / rel).is_file():
            missing.append(("(shared)", f"/{rel}"))

    if bad_query:
        errors.append("LessonEmbed src must not include ?embed=1 (component adds it):")
        for name, snippet in bad_query:
            errors.append(f"  {name}: {snippet}")

    if missing:
        print("Missing public assets for LessonEmbed src:", file=sys.stderr)
        for name, path in missing:
            print(f"  {name}: {path}", file=sys.stderr)

    if errors:
        print("Verification errors:", file=sys.stderr)
        for e in errors:
            print(f"  {e}", file=sys.stderr)

    if missing or errors:
        return 1

    total = sum(totals.values())
    parts = ", ".join(f"{k}: {v}" for k, v in totals.items())
    print(
        f"OK: {total} LessonEmbed components ({parts}); "
        f"shared embed files present; no duplicate ?embed=1 in MDX src"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())