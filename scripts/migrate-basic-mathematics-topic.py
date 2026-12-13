"""
Migrate Summation or Products from legacy notes.md → Starlight MDX + public assets.

Usage:
  python scripts/migrate-basic-mathematics-topic.py summation
  python scripts/migrate-basic-mathematics-topic.py products
  python scripts/migrate-basic-mathematics-topic.py --all
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.cli_bootstrap import add_source_root_argument, apply_source_root_from_args
from content_sync.config import ContentArea
from content_sync.migration_paths import migration_config
from content_sync.write_guard import exit_if_write_blocked

PROJECT = Path(__file__).resolve().parent.parent


def summation_dir() -> Path:
    return migration_config().area_path(ContentArea.SUMMATION).absolute


def products_dir() -> Path:
    return migration_config().area_path(ContentArea.PRODUCTS).absolute
DOCS = PROJECT / "src/content/docs/basic-mathematics"
PUBLIC = PROJECT / "public/basic-mathematics"

EMBED_SCRIPT_OLD = re.compile(
    r'<script\s+src="[^"]*qm-embed-child\.js"\s+defer\s*></script>',
    re.IGNORECASE,
)
EMBED_SCRIPT_NEW = '<script src="/embed/qm-embed-child.js" defer></script>'

ASSET_IMG_RE = re.compile(r"!\[[^\]]*\]\(assets/([^)]+)\)")

PRODUCTS_IFRAME_RE = re.compile(
    r"<iframe\s+[^>]*data-qm-embed\b[^>]*"
    r'\s+src="assets/(?P<file>[^"?]+)(?:\?[^"]*)?"\s*'
    r'[^>]*title="(?P<title>[^"]+)"[^>]*>\s*</iframe>\s*'
    r"(?:\n\s*\*If the frame is empty[^\n]*\n)?",
    re.DOTALL | re.IGNORECASE,
)

SUMMATION_QUIZ_BLOCK_RE = re.compile(
    r'<div class="summation-quiz-embed">\s*<iframe data-qm-embed.*?</iframe>\s*</div>',
    re.DOTALL | re.IGNORECASE,
)


def load_ela_module():
    path = Path(__file__).parent / "migrate-essence-chapter.py"
    spec = importlib.util.spec_from_file_location("migrate_ela", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def copy_and_patch_html(src: Path, dest: Path) -> None:
    text = src.read_text(encoding="utf-8")
    text = EMBED_SCRIPT_OLD.sub(EMBED_SCRIPT_NEW, text)
    if "qm-embed-child.js" not in text:
        if "</body>" in text:
            text = text.replace("</body>", f"{EMBED_SCRIPT_NEW}\n</body>")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding="utf-8")


def patch_summation_quiz_html(dest: Path) -> None:
    """Ensure quiz reports iframe height in embed mode."""
    text = dest.read_text(encoding="utf-8")
    if "data-qm-embed-root" not in text and "<body>" in text:
        text = text.replace("<body>", '<body>\n<div data-qm-embed-root>', 1)
        text = text.replace("</body>", "</div>\n</body>", 1)
    if "html.is-embed body" not in text and "</style>" in text:
        extra = """
  html.is-embed body { margin: 0; padding: 12px 14px 20px; }
"""
        text = text.replace("</style>", extra + "</style>", 1)
    dest.write_text(text, encoding="utf-8")


def patch_summation_basics_html(dest: Path) -> None:
    """Standalone combined page: load quiz from sibling file instead of srcdoc."""
    text = dest.read_text(encoding="utf-8")
    if "summation_quantum_quiz.html" in text and 'class="quiz-frame"' in text:
        return
    text = re.sub(
        r'<iframe class="quiz-frame"[^>]*srcdoc="[^"]*"[^>]*></iframe>',
        '<iframe class="quiz-frame" title="Summation quiz" '
        'src="summation_quantum_quiz.html?embed=1" loading="lazy"></iframe>',
        text,
        count=1,
        flags=re.DOTALL,
    )
    dest.write_text(text, encoding="utf-8")


def apply_math_pipeline(text: str, ela) -> str:
    text = ela.shorten_hat_macros(text)
    text = ela.fix_boxed_identifier_colon(text)
    text = ela.fix_det_bracket_syntax(text)
    text = re.sub(
        r"\\boxed\{\\text\{([^}]+)\}",
        lambda m: f"\\boxed{{\\mathrm{{{m.group(1).strip()}}}}}",
        text,
    )
    text = ela.normalize_single_line_display_math(text)
    text = ela.tighten_display_math_fences(text)
    text = ela.collapse_single_line_display_blocks(text)
    text = ela.collapse_boxed_multiline_math(text)
    return text


def sync_summation_assets(ela) -> dict:
    """Copy Summation HTML interactives to public/ (read-only legacy)."""
    legacy_dir = summation_dir()
    public_dir = PUBLIC / "summation"
    public_dir.mkdir(parents=True, exist_ok=True)
    html_files = ["summation_quantum_quiz.html", "Summation_Basics.html"]
    for name in html_files:
        src = legacy_dir / name
        if not src.is_file():
            raise FileNotFoundError(src)
        dest = public_dir / name
        copy_and_patch_html(src, dest)
    patch_summation_quiz_html(public_dir / "summation_quantum_quiz.html")
    patch_summation_basics_html(public_dir / "Summation_Basics.html")
    return {"topic": "summation", "html": len(html_files)}


def sync_products_assets() -> dict:
    """Copy all Products assets/ files to public/ (HTML patched)."""
    legacy_assets = products_dir() / "assets"
    public_assets = PUBLIC / "products" / "assets"
    public_assets.mkdir(parents=True, exist_ok=True)
    n_html = 0
    n_bin = 0
    for f in sorted(legacy_assets.iterdir()):
        if not f.is_file():
            continue
        dest = public_assets / f.name
        if f.suffix.lower() == ".html":
            copy_and_patch_html(f, dest)
            n_html += 1
        else:
            shutil.copy2(f, dest)
            n_bin += 1
    return {"topic": "products", "html": n_html, "binaries": n_bin}


def migrate_summation(ela, force: bool) -> dict:
    legacy_dir = summation_dir()
    notes_path = legacy_dir / "Summation_Basics.md"
    out_mdx = DOCS / "summation.mdx"
    public_dir = PUBLIC / "summation"
    url_base = "/basic-mathematics/summation"

    if out_mdx.exists() and not force:
        return {"topic": "summation", "skipped": True}

    text = notes_path.read_text(encoding="utf-8")
    text = apply_math_pipeline(text, ela)

    html_files = ["summation_quantum_quiz.html", "Summation_Basics.html"]
    for name in html_files:
        src = legacy_dir / name
        if not src.is_file():
            raise FileNotFoundError(src)
        dest = public_dir / name
        copy_and_patch_html(src, dest)
    patch_summation_quiz_html(public_dir / "summation_quantum_quiz.html")
    patch_summation_basics_html(public_dir / "Summation_Basics.html")

    quiz_url = f"{url_base}/summation_quantum_quiz.html"
    title = "Summation and quantum states quiz"
    min_h = ela.estimate_min_height("summation_quantum_quiz.html", title)
    lesson_embed = (
        f"<LessonEmbed\n"
        f'  src="{quiz_url}"\n'
        f"  title={json.dumps(title)}\n"
        f"  minHeight={{{max(min_h, 900)}}}\n"
        f"/>"
    )
    text, replaced = SUMMATION_QUIZ_BLOCK_RE.subn(lesson_embed, text)
    if replaced != 1:
        raise RuntimeError(f"Expected 1 summation quiz block, replaced {replaced}")

    text = text.replace(
        "`Summation_Basics.html`",
        f"[`Summation_Basics.html`]({url_base}/Summation_Basics.html)",
    )
    from strip_obsolete_embed_instructions import strip_obsolete_learner_embed_instructions

    text = strip_obsolete_learner_embed_instructions(text)

    title_line = "Summation Basics for Quantum Computing"
    front = f"""---
title: "Summation"
description: "Summation notation for quantum computing — lessons 1–7 with self-assessment quiz."
sidebar:
  order: 18
---

import LessonEmbed from '../../../components/LessonEmbed.astro';

"""
    out_mdx.write_text(front + text, encoding="utf-8")
    sections = len(re.findall(r"^## ", text, re.M))
    return {
        "topic": "summation",
        "sections": sections,
        "embeds": 1,
        "images": 0,
        "html": len(html_files),
        "bytes": out_mdx.stat().st_size,
    }


def migrate_products(ela, force: bool) -> dict:
    legacy_dir = products_dir()
    notes_path = legacy_dir / "Products.md"
    out_mdx = DOCS / "products.mdx"
    public_assets = PUBLIC / "products" / "assets"
    img_url = "/basic-mathematics/products/assets"
    html_url = img_url

    if out_mdx.exists() and not force:
        return {"topic": "products", "skipped": True}

    text = notes_path.read_text(encoding="utf-8")
    images = sorted(set(ASSET_IMG_RE.findall(text)))
    for img in images:
        src_img = legacy_dir / "assets" / img
        if not src_img.is_file():
            raise FileNotFoundError(f"Missing image: {src_img}")
        dest_img = public_assets / img
        dest_img.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src_img, dest_img)

    text = text.replace("](assets/", f"]({img_url}/")
    text = apply_math_pipeline(text, ela)

    anim_files: list[str] = []

    def replace_iframe(m: re.Match[str]) -> str:
        file = m.group("file").strip()
        title = m.group("title").strip()
        anim_files.append(file)
        h = ela.estimate_min_height(file, title)
        if "quiz" in file.lower():
            h = max(h, 720)
        return (
            f"<LessonEmbed\n"
            f'  src="{html_url}/{file}"\n'
            f"  title={json.dumps(title)}\n"
            f"  minHeight={{{h}}}\n"
            f"/>"
        )

    text, embed_count = PRODUCTS_IFRAME_RE.subn(replace_iframe, text)
    if embed_count != 2:
        raise RuntimeError(f"Expected 2 product iframes, got {embed_count}")

    from strip_obsolete_embed_instructions import strip_obsolete_learner_embed_instructions

    text = strip_obsolete_learner_embed_instructions(text)

    for file in sorted(set(anim_files)):
        src_html = legacy_dir / "assets" / file
        if not src_html.is_file():
            raise FileNotFoundError(f"Missing HTML: {src_html}")
        copy_and_patch_html(src_html, public_assets / file)

    front = f"""---
title: "Products"
description: "From vectors and dot products to tensor products, complex amplitudes, and quantum gates."
sidebar:
  order: 19
---

import LessonEmbed from '../../../components/LessonEmbed.astro';

"""
    out_mdx.write_text(front + text, encoding="utf-8")
    sections = len(re.findall(r"^## ", text, re.M))
    return {
        "topic": "products",
        "sections": sections,
        "embeds": embed_count,
        "images": len(images),
        "html": len(set(anim_files)),
        "bytes": out_mdx.stat().st_size,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    add_source_root_argument(parser)
    parser.add_argument("topic", nargs="?", choices=("summation", "products"))
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument(
        "--sync-assets",
        action="store_true",
        help="Copy public assets only; does not write MDX",
    )
    args = parser.parse_args()
    apply_source_root_from_args(args)
    exit_if_write_blocked(force=args.force)

    ela = load_ela_module()

    if args.sync_assets:
        print("Sync summation…", sync_summation_assets(ela))
        print("Sync products…", sync_products_assets())
        return 0

    topics: list[str] = []
    if args.all:
        topics = ["summation", "products"]
    elif args.topic:
        topics = [args.topic]
    else:
        parser.print_help()
        return 1

    for name in topics:
        print(f"Migrating {name}…")
        result = (
            migrate_summation(ela, args.force)
            if name == "summation"
            else migrate_products(ela, args.force)
        )
        if result.get("skipped"):
            print("  skipped (exists; use --force)")
        else:
            print(
                f"  sections={result['sections']} embeds={result['embeds']} "
                f"images={result.get('images', 0)} html={result['html']}"
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())