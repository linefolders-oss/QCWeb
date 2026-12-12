"""After npm run build, confirm LessonEmbed targets and shared embed scripts exist in dist.

Supports:
  - @astrojs/node SSR: static assets under dist/client/
  - Static / flat output: assets at dist/ (same paths as public/)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DIST = PROJECT / "dist"
DOCS = PROJECT / "src/content/docs"
BLOCK_RE = re.compile(r"<LessonEmbed[\s\S]*?/>")
SRC_RE = re.compile(r'src="(/[^"?]+)"')

REQUIRED_EMBED_FILES = (
    "embed/qm-embed-child.js",
    "embed/qm-embed-host.js",
    "embed/qm-embed.css",
)


def discover_asset_roots(dist: Path) -> list[tuple[str, Path]]:
    """Ordered search roots: (label, directory)."""
    roots: list[tuple[str, Path]] = []
    client = dist / "client"
    if client.is_dir():
        roots.append(("dist/client/", client))
    if (dist / "embed" / "qm-embed-child.js").is_file():
        label = "dist/"
        if not any(r[1] == dist for r in roots):
            roots.append((label, dist))
    if not roots:
        roots.append(("dist/", dist))
    return roots


def resolve_file(roots: list[tuple[str, Path]], rel: str) -> tuple[str, Path] | None:
    for label, root in roots:
        candidate = root / rel
        if candidate.is_file():
            return label, candidate
    return None


def main() -> int:
    if not DIST.is_dir():
        print("Run npm run build first (dist/ missing).", file=sys.stderr)
        return 1

    roots = discover_asset_roots(DIST)
    root_labels = ", ".join(label for label, _ in roots)
    print(f"Asset search roots (first match wins): {root_labels}")

    embed_srcs: list[str] = []
    for mdx in sorted(DOCS.rglob("*.mdx")):
        text = mdx.read_text(encoding="utf-8")
        for block in BLOCK_RE.finditer(text):
            m = SRC_RE.search(block.group(0))
            if not m:
                continue
            embed_srcs.append(m.group(1).lstrip("/"))

    required = sorted(set(embed_srcs) | set(REQUIRED_EMBED_FILES))
    missing: list[str] = []
    found: list[tuple[str, str, str]] = []

    for rel in required:
        hit = resolve_file(roots, rel)
        if hit is None:
            missing.append(rel)
        else:
            label, path = hit
            found.append((rel, label, str(path.relative_to(PROJECT))))

    if missing:
        print("Missing embed assets (not found under any search root):", file=sys.stderr)
        for p in missing:
            print(f"  {p}", file=sys.stderr)
        print(f"Searched roots: {root_labels}", file=sys.stderr)
        return 1

    embed_only = [r for r in required if r.startswith("embed/")]
    lesson_only = [r for r in required if not r.startswith("embed/")]
    print(
        f"OK: {len(lesson_only)} LessonEmbed src paths + {len(embed_only)} shared embed files "
        f"present under {root_labels}"
    )
    print("Shared embed files resolved:")
    for rel in REQUIRED_EMBED_FILES:
        row = next((f for f in found if f[0] == rel), None)
        if row:
            print(f"  {rel} -> {row[1]}{rel}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())