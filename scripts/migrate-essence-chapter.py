"""
Migrate one Essence of Linear Algebra chapter from legacy notes.md → Starlight MDX + public assets.
Usage: python scripts/migrate-essence-chapter.py 02
       python scripts/migrate-essence-chapter.py --all   # 02–16 only (never overwrites 01 without --force)
       python scripts/migrate-essence-chapter.py --sync-assets   # public/ images+animations only (01–16)
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.assets import copy_and_patch_html as _shared_copy_and_patch_html
from content_sync.cli_bootstrap import add_source_root_argument, apply_source_root_from_args
from content_sync.migration_paths import essence_root, resolve_notes_file
from content_sync.write_guard import exit_if_write_blocked

# Linefolders Essence root (via content_sync); set with --source-root before use.
PROJECT = Path(__file__).resolve().parent.parent
DOCS = PROJECT / "src/content/docs/basic-mathematics/essence-linear-algebra"
PUBLIC = PROJECT / "public/basic-mathematics/essence-linear-algebra"

# (legacy folder name, url slug, sidebar.order)
CHAPTERS: list[tuple[str, str, int]] = [
    ("01-Vectors", "01-vectors", 2),
    ("02-Linear Combinations, Span, And Basis Vectors", "02-linear-combinations-span-and-basis-vectors", 3),
    ("03-Linear Transformations And Matrices", "03-linear-transformations-and-matrices", 4),
    ("04-Matrix Multiplication As Composition", "04-matrix-multiplication-as-composition", 5),
    ("05-Three-Dimensional Linear Transformations", "05-three-dimensional-linear-transformations", 6),
    ("06-The Determinant", "06-the-determinant", 7),
    ("07-Inverse Matrices, Column Space And Null Space", "07-inverse-matrices-column-space-and-null-space", 8),
    ("08-Nonsquare Matrices As Transformations Between Dimensions", "08-nonsquare-matrices-as-transformations-between-dimensions", 9),
    ("09-Dot Products And Duality", "09-dot-products-and-duality", 10),
    ("10-Cross Products", "10-cross-products", 11),
    ("11-Cross Products In The Light Of Linear Transformations", "11-cross-products-in-the-light-of-linear-transformations", 12),
    ("12-Cramer's Rule, Explained Geometrically", "12-cramers-rule-explained-geometrically", 13),
    ("13-Change Of Basis", "13-change-of-basis", 14),
    ("14-Eigenvectors And Eigenvalues", "14-eigenvectors-and-eigenvalues", 15),
    ("15-A Quick Trick For Computing Eigenvalues", "15-a-quick-trick-for-computing-eigenvalues", 16),
    ("16-Abstract Vector Spaces", "16-abstract-vector-spaces", 17),
]

EMBED_SCRIPT_OLD = re.compile(
    r'<script\s+src="[^"]*qm-embed-child\.js"\s+defer\s*></script>',
    re.IGNORECASE,
)
EMBED_SCRIPT_NEW = '<script src="/embed/qm-embed-child.js" defer></script>'

IMAGE_RE = re.compile(r"!\[[^\]]*\]\(\.\./images/([^)]+)\)")

IFRAME_BLOCK_RE = re.compile(
    r"<iframe\s+data-qm-embed\b.*?"
    r'src="\.\./animations/(?P<file>[^"?]+)(?:\?[^"]*)?"\s*'
    r'.*?title="(?P<title>[^"]+)"\s*'
    r".*?</iframe>\s*"
    r'<p><a href="\.\./animations/[^"]+">[^<]+</a>[^<]*</p>',
    re.DOTALL | re.IGNORECASE,
)


def slug_for(num: str) -> str | None:
    for folder, slug, _ in CHAPTERS:
        if folder.startswith(f"{num}-"):
            return slug
    return None


def normalize_single_line_display_math(text: str) -> str:
    """Put display math on one line when safe (avoids MDX interpreting `{` inside math)."""

    def repl(m: re.Match[str]) -> str:
        inner = m.group(1).strip()
        if "\n" in inner or len(inner) > 220:
            return m.group(0)
        return f"$${inner}$$"

    text = re.sub(r"(?<!\$)\$\$([^\n$]+?)\$\$(?!\$)", repl, text)
    return promote_inline_math_with_braces(text)


def fix_boxed_identifier_colon(text: str) -> str:
    """MDX treats `\\boxed{y=` / `\\boxed{B:` like JSX — use `\\mathrm x` so `{` is followed by `\\`."""

    text = re.sub(
        r"\\boxed\{\\text\{([A-Za-z])\}([=:])",
        lambda m: f"\\boxed{{\\mathrm {m.group(1)}{m.group(2)}",
        text,
    )
    return re.sub(
        r"\\boxed\{([A-Za-z])([=:])",
        lambda m: f"\\boxed{{\\mathrm {m.group(1)}{m.group(2)}",
        text,
    )


def fix_det_bracket_syntax(text: str) -> str:
    """MDX can parse `\\det([` as JS; use \\left(\\right) delimiters."""

    text = re.sub(
        r"\\det\(\[([^\]]+)\]\)",
        lambda m: f"\\det\\left([{m.group(1)}]\\right)",
        text,
    )
    # Repair a previous bad substitution if re-running
    text = re.sub(
        r"\\det\\left\(\[([^\]]+)\\right\)",
        lambda m: f"\\det\\left([{m.group(1)}]\\right)",
        text,
    )
    return text


def shorten_hat_macros(text: str) -> str:
    return (
        text.replace(r"\hat{\mathbf i}", r"\hat\imath")
        .replace(r"\hat{\mathbf j}", r"\hat\jmath")
        .replace(r"\hat{\mathbf k}", r"\hat k")
        .replace(r"\hat{\imath}", r"\hat\imath")
        .replace(r"\hat{\jmath}", r"\hat\jmath")
    )


def collapse_boxed_multiline_math(text: str) -> str:
    """Join 2–3 line $$\\boxed{...} blocks only."""

    def repl(m: re.Match[str]) -> str:
        body = " ".join(m.group(1).split())
        return f"$${body}$$"

    return re.sub(
        r"\$\$\s*\n(\\boxed\{[^$]*?)\n\s*([^$\n]+)\n\$\$",
        repl,
        text,
    )


def collapse_single_line_display_blocks(text: str) -> str:
    """Collapse each $$ … $$ block onto one line (safe scan); helps MDX + KaTeX."""

    out: list[str] = []
    i = 0
    while i < len(text):
        start = text.find("$$", i)
        if start == -1:
            out.append(text[i:])
            break
        out.append(text[i:start])
        end = text.find("$$", start + 2)
        if end == -1:
            out.append(text[start:])
            break
        body = text[start + 2 : end].strip()
        if len(body) <= 420 and "\n" in body:
            body = " ".join(line.strip() for line in body.splitlines() if line.strip())
        out.append(f"$${body}$$")
        i = end + 2
    return "".join(out)


def tighten_display_math_fences(text: str) -> str:
    """Remove blank lines immediately inside $$ … $$ (MDX can treat them as outside math)."""

    text = re.sub(r"\$\$\s*\n\s*\n+", "$$\n", text)
    text = re.sub(r"\n\s*\n+\s*\$\$", "\n$$", text)
    return text


def promote_inline_math_with_braces(text: str) -> str:
    """Promote only inline math that reliably breaks MDX (matrices, fractions, etc.)."""

    triggers = (
        "\\begin{",
        "\\boxed{",
        "\\frac{",
        "\\det([",
        "\\begin{aligned}",
        "\\end{aligned}",
        "\\begin{bmatrix}",
    )

    def repl(m: re.Match[str]) -> str:
        inner = m.group(1)
        if not any(t in inner for t in triggers):
            return m.group(0)
        return f"\n$$\n{inner.strip()}\n$$\n"

    return re.sub(r"(?<!\$)\$([^\n$]+?)\$(?!\$)", repl, text)


def estimate_min_height(html_name: str, title: str) -> int:
    name = html_name.lower()
    if "3d" in name or "volume" in name:
        return 680
    if "explore" in name or "matrix" in name or "transformation" in name:
        return 620
    if "quiz" in name:
        return 520
    if len(title) > 60:
        return 600
    return 560


def copy_and_patch_html(src: Path, dest: Path) -> None:
    _shared_copy_and_patch_html(src, dest)


def _chapter_notes_path(legacy_dir: Path) -> Path:
    found = resolve_notes_file(
        "notes/lecture-notes.md",
        "notes/notes.md",
        base=legacy_dir,
    )
    if found:
        return found
    raise FileNotFoundError(legacy_dir / "notes/lecture-notes.md")


def sync_chapter_public_assets(folder: str, slug: str) -> dict[str, int]:
    """Copy legacy images/ and animations/ into public/ (HTML embed script patched). Read-only on legacy."""
    legacy_dir = essence_root() / folder
    public_base = PUBLIC / slug
    counts = {"images": 0, "animations": 0}
    for sub, patch_html in (("images", False), ("animations", True)):
        src_dir = legacy_dir / sub
        if not src_dir.is_dir():
            continue
        dest_dir = public_base / sub
        dest_dir.mkdir(parents=True, exist_ok=True)
        for f in sorted(src_dir.iterdir()):
            if not f.is_file():
                continue
            dest = dest_dir / f.name
            if patch_html and f.suffix.lower() == ".html":
                copy_and_patch_html(f, dest)
            else:
                shutil.copy2(f, dest)
            counts[sub] += 1
    return counts


def sync_all_public_assets() -> list[dict]:
    """Sync every Essence chapter folder (01–16) to public/. Does not write MDX."""
    results = []
    for folder, slug, _ in CHAPTERS:
        results.append({"slug": slug, **sync_chapter_public_assets(folder, slug)})
    return results


def migrate_chapter(folder: str, slug: str, order: int, force: bool) -> dict:
    legacy_dir = essence_root() / folder
    notes = _chapter_notes_path(legacy_dir)
    if not notes.is_file():
        raise FileNotFoundError(notes)

    out_mdx = DOCS / f"{slug}.mdx"
    if out_mdx.exists() and not force and slug == "01-vectors":
        return {"slug": slug, "skipped": True}

    text = notes.read_text(encoding="utf-8")
    public_base = PUBLIC / slug
    img_urls = f"/basic-mathematics/essence-linear-algebra/{slug}/images"
    anim_urls = f"/basic-mathematics/essence-linear-algebra/{slug}/animations"

    images = sorted(set(IMAGE_RE.findall(text)))
    for img in images:
        src_img = legacy_dir / "images" / img
        if not src_img.is_file():
            raise FileNotFoundError(f"Missing image: {src_img}")
        dest_img = public_base / "images" / img
        dest_img.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_img, dest_img)

    text = text.replace("../images/", f"{img_urls}/")
    text = shorten_hat_macros(text)
    text = fix_boxed_identifier_colon(text)
    text = fix_det_bracket_syntax(text)
    text = normalize_single_line_display_math(text)
    text = tighten_display_math_fences(text)
    text = collapse_single_line_display_blocks(text)
    text = collapse_boxed_multiline_math(text)

    anim_files: list[str] = []

    def replace_iframe(m: re.Match[str]) -> str:
        file = m.group("file").strip()
        title = m.group("title").strip()
        anim_files.append(file)
        h = estimate_min_height(file, title)
        title_prop = f"title={json.dumps(title)}"
        return (
            f"<LessonEmbed\n"
            f'  src="{anim_urls}/{file}"\n'
            f"  {title_prop}\n"
            f"  minHeight={{{h}}}\n"
            f"/>"
        )

    text, embed_count = IFRAME_BLOCK_RE.subn(replace_iframe, text)

    from strip_obsolete_embed_instructions import strip_obsolete_learner_embed_instructions

    text = strip_obsolete_learner_embed_instructions(text)

    # Copy referenced animations
    for file in sorted(set(anim_files)):
        src_html = legacy_dir / "animations" / file
        if not src_html.is_file():
            raise FileNotFoundError(f"Missing animation: {src_html}")
        copy_and_patch_html(src_html, public_base / "animations" / file)

    title_line = text.splitlines()[0].lstrip("# ").strip() if text.startswith("#") else folder
    desc = f"Essence of Linear Algebra — {title_line}"
    title_yaml = title_line.replace('"', '\\"')

    front = f"""---
title: "{title_yaml}"
description: "{desc.replace(chr(34), '\\"')}"
sidebar:
  order: {order}
---

"""
    if embed_count:
        front += "import LessonEmbed from '../../../../components/LessonEmbed.astro';\n\n"

    out_mdx.parent.mkdir(parents=True, exist_ok=True)
    out_mdx.write_text(front + text, encoding="utf-8")

    sections = len(re.findall(r"^## ", text, re.M))
    return {
        "slug": slug,
        "embeds": embed_count,
        "images": len(images),
        "animations": len(set(anim_files)),
        "sections": sections,
        "bytes": out_mdx.stat().st_size,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    add_source_root_argument(parser)
    parser.add_argument("chapter", nargs="?", help="Chapter number 01–16, or --all")
    parser.add_argument("--all", action="store_true", help="Migrate 02–16")
    parser.add_argument("--force", action="store_true", help="Overwrite existing MDX (including 01)")
    parser.add_argument(
        "--sync-assets",
        action="store_true",
        help="Copy images/animations to public/ only (all chapters 01–16); does not write MDX",
    )
    args = parser.parse_args()
    apply_source_root_from_args(args)
    exit_if_write_blocked(force=args.force)

    if args.sync_assets:
        for row in sync_all_public_assets():
            print(
                f"  {row['slug']}: images={row['images']} animations={row['animations']}"
            )
        return 0

    if args.all:
        targets = [(f, s, o) for f, s, o in CHAPTERS if not f.startswith("01-")]
    else:
        num = (args.chapter or "").zfill(2)
        if not num.isdigit():
            print("Provide chapter number or --all", file=sys.stderr)
            return 1
        targets = [(f, s, o) for f, s, o in CHAPTERS if f.startswith(f"{num}-")]
        if not targets:
            print(f"Unknown chapter {num}", file=sys.stderr)
            return 1
        if num == "01" and not args.force:
            print("Skip 01 (use --force to regenerate); pilot already exists.")
            return 0

    results = []
    for folder, slug, order in targets:
        print(f"Migrating {folder} → {slug}.mdx …")
        results.append(migrate_chapter(folder, slug, order, args.force))
        r = results[-1]
        if r.get("skipped"):
            print("  skipped")
        else:
            print(
                f"  sections={r['sections']} embeds={r['embeds']} "
                f"images={r['images']} anims={r['animations']}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())