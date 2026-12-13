"""
Migrate QC course modules 01–03 from legacy archive → Starlight MDX + public assets.

Usage:
  python scripts/migrate-qm-modules-01-03.py
  python scripts/migrate-qm-modules-01-03.py --force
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
from content_sync.migration_paths import class_notes_root, module_dir, resolve_notes_file
from content_sync.write_guard import exit_if_write_blocked

PROJECT = Path(__file__).resolve().parent.parent
DOCS = PROJECT / "src/content/docs/quantum-mechanics"
PUBLIC_QM = PROJECT / "public/quantum-mechanics"
DOWNLOADS = PROJECT / "public/downloads/quantum-mechanics"

EMBED_SCRIPT_OLD = re.compile(
    r'<script\s+src="[^"]*qm-embed-child\.js"\s*defer\s*></script>',
    re.IGNORECASE,
)
EMBED_SCRIPT_NEW = '<script src="/embed/qm-embed-child.js" defer></script>'

IMG_PATTERNS = [
    re.compile(r"!\[[^\]]*\]\(\.\./images/([^)]+)\)"),
    re.compile(r"!\[[^\]]*\]\(images/([^)]+)\)"),
    re.compile(r"!\[[^\]]*\]\(\.\./\.\./images/([^)]+)\)"),
    re.compile(r"!\[[^\]]*\]\(assets/([^)]+)\)"),
]

IFRAME_RE = re.compile(
    r"<iframe\s+[^>]*data-qm-embed\b[^>]*"
    r'\s+src="(?P<src>[^"?]+)(?:\?[^"]*)?"\s*'
    r'(?:[^>]*title="(?P<title>[^"]+)")?[^>]*>\s*</iframe>',
    re.DOTALL | re.IGNORECASE,
)

ANIM_LINK_IN_BLOCKQUOTE_RE = re.compile(
    r"(> \*\*Interactive[^*\n]*\*\*[^\n]*\[[^\]]+\]\(animations/(?P<file>[^)]+)\)[^\n]*\n)",
    re.IGNORECASE,
)

PRECOURSE_TOPICS: list[tuple[str, str, int]] = [
    ("01-introduction-to-linear-algebra", "01 — Introduction to Linear Algebra", 2),
    ("02-scalars-and-vectors", "02 — Scalars and Vectors", 3),
    ("03-vector-operations", "03 — Vector Operations", 4),
    ("04-matrices", "04 — Matrices", 5),
    ("05-matrix-operations", "05 — Matrix Operations", 6),
    ("06-linear-equations", "06 — Linear Equations", 7),
    ("07-important-formulas", "07 — Important Formulas", 8),
    ("08-worked-examples", "08 — Worked Examples", 9),
    ("09-questions-to-revise", "09 — Questions to Revise", 10),
]


def load_ela():
    path = Path(__file__).parent / "migrate-essence-chapter.py"
    spec = importlib.util.spec_from_file_location("migrate_ela", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def apply_math_pipeline(text: str, ela) -> str:
    text = text.replace("\\[", "\n$$\n").replace("\\]", "\n$$\n")
    text = text.replace("\\(", "$").replace("\\)", "$")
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
    text = escape_curly_braces_in_inline_math(text)
    return text


def escape_curly_braces_in_inline_math(text: str) -> str:
    """MDX parses `{` inside table cells; escape braces in inline `$...$` only."""

    def repl(m: re.Match[str]) -> str:
        body = m.group(1)
        if "{" not in body and "}" not in body:
            return m.group(0)
        body = body.replace("{", r"\lbrace ").replace("}", r"\rbrace ")
        return f"${body}$"

    parts = re.split(r"(\$\$[\s\S]*?\$\$)", text)
    out: list[str] = []
    for i, seg in enumerate(parts):
        if i % 2 == 1:
            out.append(seg)
        else:
            out.append(re.sub(r"\$([^$\n]+)\$", repl, seg))
    return "".join(out)


def copy_and_patch_html(src: Path, dest: Path) -> None:
    text = src.read_text(encoding="utf-8")
    text = re.sub(
        r'src="(?:\.\./)+04-Shared-Resources/embed/qm-embed-child\.js"',
        'src="/embed/qm-embed-child.js"',
        text,
        flags=re.IGNORECASE,
    )
    text = EMBED_SCRIPT_OLD.sub(EMBED_SCRIPT_NEW, text)
    if "/embed/qm-embed-child.js" not in text and "qm-embed-child.js" not in text:
        if "</body>" in text:
            text = text.replace("</body>", f"{EMBED_SCRIPT_NEW}\n</body>")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding="utf-8")


def collect_images(text: str) -> set[str]:
    found: set[str] = set()
    for pat in IMG_PATTERNS:
        found.update(pat.findall(text))
    return found


def escape_lt_before_digits_in_prose(text: str) -> str:
    """Prevent MDX from parsing `<21` as JSX in prose (leave math segments unchanged)."""
    segments = re.split(r"(\$\$[\s\S]*?\$\$|\$[^\n$]+\$)", text)
    out: list[str] = []
    for i, seg in enumerate(segments):
        if i % 2 == 1:
            out.append(seg)
        else:
            seg = re.sub(r"<(\d)", r"&lt;\1", seg)
            seg = re.sub(r"(?<![<\w])<M(?![a-z])", "&lt;M", seg)
            seg = re.sub(r"(?<![<\w])<N(?![a-z])", "&lt;N", seg)
            out.append(seg)
    return "".join(out)


def _strip_obsolete_embed_instructions(text: str) -> str:
    from strip_obsolete_embed_instructions import strip_obsolete_learner_embed_instructions

    return strip_obsolete_learner_embed_instructions(text)


def _strip_learner_pdf_txt(text: str) -> str:
    from strip_learner_pdf_txt import strip_learner_pdf_txt_references

    return strip_learner_pdf_txt_references(text)


def sanitize_for_mdx(text: str) -> str:
    """Strip legacy HTML wrappers/comments that break MDX parsing."""
    text = re.sub(r"<!-- markdownlint-disable MD033 -->\s*\n?", "", text)
    text = re.sub(r"<!-- markdownlint-enable MD033 -->\s*\n?", "", text)
    text = re.sub(r"\s*<!-- markdownlint-disable-line MD024 -->\s*", "", text)
    text = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    text = re.sub(r'<div class="(?:demo-frame|example-box)">\s*\n?', "\n", text)
    text = re.sub(r"\n</div>\s*\n", "\n\n", text)
    text = escape_lt_before_digits_in_prose(text)
    text = re.sub(r"(\|[^\n]+\|)\n(\$\$)", r"\1\n\n\2", text)
    fixed_lines: list[str] = []
    for line in text.splitlines():
        if line.strip().startswith("|"):
            parts = re.split(r"(\$[^$]+\$)", line)
            for i in range(0, len(parts), 2):
                seg = parts[i]
                seg = re.sub(r"(?<![&])<M(?!\w)", "&lt;M", seg)
                seg = re.sub(r">(\d)", r"&gt;\1", seg)
                parts[i] = seg
            line = "".join(parts)
        fixed_lines.append(line)
    text = "\n".join(fixed_lines) + ("\n" if text.endswith("\n") else "")
    text = _strip_obsolete_embed_instructions(text)
    return _strip_learner_pdf_txt(text)


def rewrite_images(text: str, public_img_prefix: str, public_url_root: str = "") -> str:
    text = text.replace("](../images/", f"]({public_img_prefix}/")
    text = text.replace("](../../images/", f"]({public_img_prefix}/")
    text = text.replace("](images/", f"]({public_img_prefix}/")
    if public_url_root:
        text = text.replace("](assets/", f"]({public_url_root}/assets/")
    return text


def rewrite_animation_links(text: str, public_url_root: str) -> str:
    text = text.replace("](../animations/", f"]({public_url_root}/animations/")
    text = text.replace("](../../animations/", f"]({public_url_root}/animations/")
    text = text.replace("](animations/", f"]({public_url_root}/animations/")
    return text


def inject_linked_animation_embeds(text: str, public_url_root: str, ela) -> tuple[str, int]:
    """Add LessonEmbed after first markdown link to each animations/*.html (if not already embedded)."""
    embedded: set[str] = set()
    for m in re.finditer(
        re.escape(public_url_root) + r"/animations/([^\"?]+)",
        text,
    ):
        embedded.add(m.group(1).replace("\\", "/"))
    count = 0
    link_re = re.compile(
        r"(\[[^\]]+\]\((?:\.\./)?animations/(?P<file>[^)]+\.html)\))"
    )

    def repl(m: re.Match[str]) -> str:
        nonlocal count
        file = m.group("file").strip()
        if file in embedded:
            return m.group(1)
        embedded.add(file)
        label_m = re.match(r"\[([^\]]+)\]", m.group(1))
        title = (label_m.group(1) if label_m else file).strip()[:120]
        h = ela.estimate_min_height(file, title)
        if "quiz" in file.lower():
            h = max(h, 680)
        count += 1
        return (
            m.group(1)
            + "\n\n<LessonEmbed\n"
            + f'  src="{public_url_root}/animations/{file}"\n'
            + f"  title={json.dumps(title, ensure_ascii=False)}\n"
            + f"  minHeight={{{h}}}\n"
            + "/>\n\n"
        )

    return link_re.sub(repl, text), count


def resolve_legacy_asset(legacy_lesson_dir: Path, rel: str) -> Path:
    rel = rel.replace("\\", "/").strip()
    if rel.startswith("./"):
        rel = rel[2:]
    if rel.startswith("../"):
        base = legacy_lesson_dir.parent
        parts = rel.split("/")
        up = sum(1 for p in parts if p == "..")
        rest = [p for p in parts if p not in ("..", ".")]
        resolved = base
        for _ in range(up - 1):
            resolved = resolved.parent
        return (resolved / "/".join(rest)).resolve()
    return (legacy_lesson_dir / rel).resolve()


def sync_lesson_public_assets(
    *,
    legacy_notes: Path,
    legacy_lesson_dir: Path,
    public_asset_root: Path,
    embed_url_map: dict[str, str] | None = None,
    legacy_image_dirs: list[Path] | None = None,
) -> dict[str, int]:
    """Copy images and iframe HTML from legacy notes into public/. Read-only on legacy."""
    text = legacy_notes.read_text(encoding="utf-8")
    images = collect_images(text)
    search_dirs = legacy_image_dirs or []
    search_dirs.extend(
        [
            legacy_lesson_dir.parent / "images",
            legacy_lesson_dir / "images",
        ]
    )
    for img in sorted(images):
        asset_cand = legacy_lesson_dir / "assets" / img
        if asset_cand.is_file():
            src = asset_cand
            dest = public_asset_root / "assets" / img
        else:
            src = resolve_legacy_asset(legacy_lesson_dir, f"../images/{img}")
            if not src.is_file():
                src = resolve_legacy_asset(legacy_lesson_dir, f"images/{img}")
            if not src.is_file():
                for d in search_dirs:
                    cand = d / img
                    if cand.is_file():
                        src = cand
                        break
            if not src.is_file():
                raise FileNotFoundError(f"Missing image {img} for {legacy_notes}")
            dest = public_asset_root / "images" / img
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)

    html_copied: set[str] = set()
    for m in IFRAME_RE.finditer(text):
        src_rel = m.group("src").strip().replace("\\", "/")
        if embed_url_map and src_rel in embed_url_map:
            continue
        legacy_html = resolve_legacy_asset(legacy_lesson_dir, src_rel)
        if not legacy_html.is_file():
            raise FileNotFoundError(f"Missing HTML {src_rel}")
        clean = "/".join(p for p in Path(src_rel).parts if p != "..")
        copy_and_patch_html(legacy_html, public_asset_root / clean)
        html_copied.add(clean)

    for m in ANIM_LINK_IN_BLOCKQUOTE_RE.finditer(text):
        file = m.group("file").strip()
        legacy_html = legacy_lesson_dir / "animations" / file
        if not legacy_html.is_file():
            raise FileNotFoundError(legacy_html)
        copy_and_patch_html(legacy_html, public_asset_root / "animations" / file)
        html_copied.add(file)

    return {"images": len(images), "html": len(html_copied)}


def sync_lesson_media_trees(lesson_root: Path, public_asset_root: Path) -> None:
    """Copy entire lesson images/ and animations/ trees (HTML patched)."""
    for sub in ("images", "animations"):
        src_dir = lesson_root / sub
        if not src_dir.is_dir():
            continue
        dest_dir = public_asset_root / sub
        dest_dir.mkdir(parents=True, exist_ok=True)
        for f in sorted(src_dir.iterdir()):
            if not f.is_file():
                continue
            dest = dest_dir / f.name
            if sub == "animations" and f.suffix.lower() == ".html":
                copy_and_patch_html(f, dest)
            else:
                shutil.copy2(f, dest)


def migrate_notes_lesson(
    *,
    legacy_notes: Path,
    out_mdx: Path,
    legacy_lesson_dir: Path,
    public_asset_root: Path,
    public_url_root: str,
    title: str,
    description: str,
    sidebar_order: int,
    ela,
    extra_imports: str = "",
    link_rewrites: list[tuple[re.Pattern[str], str]] | None = None,
    embed_url_map: dict[str, str] | None = None,
    legacy_image_dirs: list[Path] | None = None,
    legacy_media_root: Path | None = None,
    embed_animation_links: bool = False,
    force: bool,
) -> dict:
    if legacy_media_root and legacy_media_root.is_dir():
        sync_lesson_media_trees(legacy_media_root, public_asset_root)
    asset_stats = sync_lesson_public_assets(
        legacy_notes=legacy_notes,
        legacy_lesson_dir=legacy_lesson_dir,
        public_asset_root=public_asset_root,
        embed_url_map=embed_url_map,
        legacy_image_dirs=legacy_image_dirs,
    )
    if out_mdx.exists() and not force:
        return {"skipped": True, "path": str(out_mdx), **asset_stats}

    text = legacy_notes.read_text(encoding="utf-8")
    public_img = f"{public_url_root}/images"
    text = rewrite_images(text, public_img, public_url_root)
    text = apply_math_pipeline(text, ela)

    embed_count = 0
    if embed_animation_links:
        text, link_embeds = inject_linked_animation_embeds(text, public_url_root, ela)
        embed_count += link_embeds

    text = rewrite_animation_links(text, public_url_root)

    def iframe_repl(m: re.Match[str]) -> str:
        nonlocal embed_count
        src_rel = m.group("src").strip().replace("\\", "/")
        title_t = (m.group("title") or "").strip()
        if not title_t:
            title_t = Path(src_rel).name.replace("_", " ").replace("-", " ").replace(".html", "").title()
        if embed_url_map and src_rel in embed_url_map:
            page_url = embed_url_map[src_rel]
        else:
            clean = "/".join(p for p in Path(src_rel).parts if p != "..")
            page_url = f"{public_url_root}/{clean}"
        h = ela.estimate_min_height(Path(page_url).name, title_t)
        if "quiz" in page_url.lower() or "speaker" in page_url.lower():
            h = max(h, 680)
        embed_count += 1
        return (
            f"<LessonEmbed\n"
            f'  src="{page_url}"\n'
            f"  title={json.dumps(title_t, ensure_ascii=False)}\n"
            f"  minHeight={{{h}}}\n"
            f"/>"
        )

    text, n_if = IFRAME_RE.subn(iframe_repl, text)
    embed_count += n_if

    html_copied: set[str] = set()

    def bq_repl(m: re.Match[str]) -> str:
        nonlocal embed_count
        block = m.group(1)
        file = m.group("file").strip()
        html_copied.add(file)
        nice = file.replace("_", " ").replace(".html", "").title()
        url = f"{public_url_root}/animations/{file}"
        h = max(ela.estimate_min_height(file, nice), 620)
        embed_count += 1
        embed = (
            f"<LessonEmbed\n"
            f'  src="{url}"\n'
            f"  title={json.dumps(nice, ensure_ascii=False)}\n"
            f"  minHeight={{{h}}}\n"
            f"/>"
        )
        return block + "\n\n" + embed + "\n\n"

    text, _ = ANIM_LINK_IN_BLOCKQUOTE_RE.subn(bq_repl, text)

    if link_rewrites:
        for pat, repl in link_rewrites:
            text = pat.sub(repl, text)

    text = sanitize_for_mdx(text)

    imports = "import LessonEmbed from '../../../../components/LessonEmbed.astro';\n"
    if embed_count:
        front_imports = imports + extra_imports
    else:
        front_imports = extra_imports

    if embed_count and "LessonEmbed" not in front_imports:
        front_imports = imports + front_imports

    front = f"""---
title: "{title.replace('"', '\\"')}"
description: "{description.replace('"', '\\"')}"
sidebar:
  order: {sidebar_order}
---

"""
    if front_imports.strip():
        front += front_imports + "\n"

    out_mdx.parent.mkdir(parents=True, exist_ok=True)
    out_mdx.write_text(front + text, encoding="utf-8")
    sections = len(re.findall(r"^## ", text, re.M))
    return {
        "sections": sections,
        "embeds": embed_count,
        "images": asset_stats["images"],
        "html": asset_stats["html"],
        "bytes": out_mdx.stat().st_size,
    }


def write_index(path: Path, title: str, description: str, order: int, body: str) -> None:
    front = f"""---
title: "{title.replace('"', '\\"')}"
description: "{description.replace('"', '\\"')}"
sidebar:
  order: {order}
---

"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(front + body, encoding="utf-8")


def copy_download(src: Path, dest: Path) -> None:
    """Learner-facing PDF/TXT files are not published under public/downloads/."""
    _ = (src, dest)


def migrate_module_01(ela, force: bool) -> dict:
    mod_legacy = module_dir(1)
    mod_docs = DOCS / "module-01-pre-course"
    pub = PUBLIC_QM / "module-01-pre-course"
    url = "/quantum-mechanics/module-01-pre-course"

    html_src = mod_legacy / "linear-algebra-lecture-with-visualizations.html"
    copy_and_patch_html(html_src, pub / html_src.name)

    body = f"""Pre-course material before the main IIT Delhi quantum computing sequence.

## Interactive lecture

The primary study artifact for this module is the **interactive lecture with visualizations** (MathJax on page load; uses CDN [MathJax 3](https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/) and [Google Fonts](https://fonts.googleapis.com/) — requires network in the browser).

<LessonEmbed
  src="{url}/linear-algebra-lecture-with-visualizations.html"
  title="Linear algebra: from complex vector spaces to tensor products"
  minHeight={{1200}}
/>

## Nine topic folders

The course index lists nine numbered topics under `Notes/`. In the legacy archive, each folder’s `notes.md` is **currently empty** (content was not preserved when section files were reorganized into per-topic folders). The topic pages below describe each intended unit and link back to this module overview and the interactive lecture.
"""
    mod_docs.mkdir(parents=True, exist_ok=True)
    (mod_docs / "index.mdx").write_text(
        f"""---
title: "Module 01 — Pre-Course Videos and Notes"
description: "Pre-course linear algebra bootcamp and interactive lecture."
sidebar:
  order: 1
---

import LessonEmbed from '../../../../components/LessonEmbed.astro';

{body}
""",
        encoding="utf-8",
    )

    folder_map = {
        "01-introduction-to-linear-algebra": "01_Introduction_to_Linear_Algebra",
        "02-scalars-and-vectors": "02_Scalars_and_Vectors",
        "03-vector-operations": "03_Vector_Operations",
        "04-matrices": "04_Matrices",
        "05-matrix-operations": "05_Matrix_Operations",
        "06-linear-equations": "06_Linear_Equations",
        "07-important-formulas": "07_Important_Formulas",
        "08-worked-examples": "08_Worked_Examples",
        "09-questions-to-revise": "09_Questions_To_Revise",
    }
    results = []
    for slug, title, order in PRECOURSE_TOPICS:
        legacy_folder = folder_map[slug]
        notes = mod_legacy / "Notes" / f"{legacy_folder}.md"
        body = f"""# {title}

> **Archive status:** Legacy `{notes.relative_to(class_notes_root().parent).as_posix()}` is empty in the read-only archive. Content for this topic is covered in the [module interactive lecture]({url}/linear-algebra-lecture-with-visualizations.html) and the [module overview]({url}/).

## Study path

1. Read this topic title in the [course index](/quantum-mechanics/).
2. Work through the [interactive lecture](/quantum-mechanics/module-01-pre-course/) (Parts 1–4, 18 checkpoints).

"""
        out = mod_docs / f"{slug}.mdx"
        if out.exists() and not force:
            results.append({"slug": slug, "skipped": True})
            continue
        front_l = f"""---
title: "{title.replace('"', '\\"')}"
description: "Pre-course topic — {title.split('—', 1)[-1].strip()}"
sidebar:
  order: {order}
---

"""
        out.write_text(front_l + body, encoding="utf-8")
        results.append({"slug": slug, "sections": 1, "embeds": 0, "placeholder": True})
    return {"module": 1, "lessons": results, "html": 1}


def migrate_module_02(ela, force: bool) -> dict:
    mod_legacy = module_dir(2)
    mod_docs = DOCS / "module-02-mathematical-foundations-part-a"
    pub = PUBLIC_QM / "module-02-mathematical-foundations-part-a"
    url = "/quantum-mechanics/module-02-mathematical-foundations-part-a"
    img_legacy = mod_legacy / "images"
    pub_img = pub / "images"
    pub_img.mkdir(parents=True, exist_ok=True)
    for f in img_legacy.glob("*"):
        if f.is_file() and not f.name.startswith("_"):
            shutil.copy2(f, pub_img / f.name)

    write_index(
        mod_docs / "index.md",
        "Module 02 — Mathematical Foundations Part A",
        "Complex numbers and linear algebra refresher for quantum computing.",
        1,
        f"""Mathematical foundations before quantum computing formalism.

## Lessons

- [Mathematical Foundations Part A]({url}/mathematical-foundations-part-a/)
- [Linear Algebra Refresher]({url}/linear-algebra-refresher/)

The written lessons on this site are the canonical study material.
""",
    )

    shared_img = [mod_legacy / "images"]
    r1 = migrate_notes_lesson(
        legacy_notes=mod_legacy / "01 Mathematical Foundations Part A Notes.md",
        out_mdx=mod_docs / "mathematical-foundations-part-a.mdx",
        legacy_lesson_dir=mod_legacy,
        public_asset_root=pub,
        public_url_root=url,
        title="Mathematical Foundations Part A",
        description="Complex numbers, polar form, and roots of unity for quantum computing.",
        sidebar_order=2,
        ela=ela,
        legacy_image_dirs=shared_img,
        force=force,
    )
    r2 = migrate_notes_lesson(
        legacy_notes=mod_legacy / "02 Linear Algebra Refresher for Quantum Computing Notes.md",
        out_mdx=mod_docs / "linear-algebra-refresher.mdx",
        legacy_lesson_dir=mod_legacy,
        public_asset_root=pub,
        public_url_root=url,
        title="Linear Algebra Refresher",
        description="Vectors in C², inner products, bases, and Parseval for quantum computing.",
        sidebar_order=3,
        ela=ela,
        legacy_image_dirs=shared_img,
        force=force,
    )
    return {"module": 2, "lessons": [r1, r2], "images_shared": len(list(pub_img.glob("*")))}


def migrate_module_03(ela, force: bool) -> dict:
    mod_legacy = module_dir(3)
    mod_docs = DOCS / "module-03-qc-foundations"
    pub = PUBLIC_QM / "module-03-qc-foundations"
    url = "/quantum-mechanics/module-03-qc-foundations"

    (pub / "images").mkdir(parents=True, exist_ok=True)
    for f in (mod_legacy / "images").glob("*"):
        if f.is_file():
            shutil.copy2(f, pub / "images" / f.name)

    pkg = mod_legacy / "03 QC Foundations"
    pkg_pub = pub / "qc-foundations-package"
    (pkg_pub / "images").mkdir(parents=True, exist_ok=True)
    for f in (pkg / "images").glob("*"):
        if f.is_file() and not f.name.startswith("_"):
            shutil.copy2(f, pkg_pub / "images" / f.name)

    bloch_pub = pub / "bloch-sphere"
    bloch_legacy = mod_legacy / "Quantum_Notes_Updated_Bloch_Sphere"
    (bloch_pub / "images").mkdir(parents=True, exist_ok=True)
    for f in (bloch_legacy / "images").glob("*"):
        if f.is_file():
            shutil.copy2(f, bloch_pub / "images" / f.name)

    write_index(
        mod_docs / "index.md",
        "Module 03 — QC Foundations",
        "Quantum computing intuition: phase, qubits, gates, and linear-algebra package.",
        1,
        f"""First quantum computing foundations module (Part A).

## Lessons

- [QC Foundations Part A]({url}/qc-foundations-part-a/) — intuition, phase, Bloch sphere intro
- [QC Foundations — linear algebra package]({url}/qc-foundations-linear-algebra-package/) — bases, matrices, circuits
- [Bloch sphere — updated notes]({url}/bloch-sphere-updated-notes/)

""",
    )

    la_ref = "/quantum-mechanics/module-02-mathematical-foundations-part-a/linear-algebra-refresher/"
    link_fixes = [
        (
            re.compile(
                r"\]\(\.\./\.\./02-Mathematical-Foundations-Part-A/02-Linear-Algebra-Refresher/notes\.md\)"
            ),
            f"]({la_ref})",
        ),
    ]

    interactive_map = {
        "../interactive/phasor-explorer.html": f"{url}/interactive/phasor-explorer.html",
        "../interactive/speaker-phase-corrected.html": f"{url}/interactive/speaker-phase-corrected.html",
    }

    for name in ("phasor-explorer.html", "speaker-phase-corrected.html"):
        copy_and_patch_html(
            mod_legacy / "interactive" / name, pub / "interactive" / name
        )

    r1 = migrate_notes_lesson(
        legacy_notes=mod_legacy / "01 QC Foundations Part A Notes.md",
        out_mdx=mod_docs / "qc-foundations-part-a.mdx",
        legacy_lesson_dir=mod_legacy,
        public_asset_root=pub,
        public_url_root=url,
        title="QC Foundations Part A",
        description="Polarizers, superposition, phase, and Bloch sphere intuition.",
        sidebar_order=2,
        ela=ela,
        extra_imports="import InteractivePhaseDemo from '../../../../components/InteractivePhaseDemo.astro';\n",
        link_rewrites=link_fixes,
        embed_url_map=interactive_map,
        force=force,
    )
    part_a = mod_docs / "qc-foundations-part-a.mdx"
    if part_a.is_file() and "InteractivePhaseDemo" not in part_a.read_text(encoding="utf-8"):
        t = part_a.read_text(encoding="utf-8")
        marker = "Phase and phasor explorer"
        if marker in t:
            t = t.replace(
                'title="Phase and phasor explorer"',
                'title="Phase and phasor explorer"',
                1,
            )
        t = t.replace(
            'minHeight={680}\n/>',
            'minHeight={680}\n/>\n\n### Native phasor sketch (Astro)\n\nSupplementary rotating-phasor demo (site component; not a replacement for the HTML explorer above).\n\n<InteractivePhaseDemo />\n',
            1,
        )
        part_a.write_text(t, encoding="utf-8")

    pkg_url = f"{url}/qc-foundations-package"
    r2 = migrate_notes_lesson(
        legacy_notes=pkg / "03 QC Foundations.md",
        out_mdx=mod_docs / "qc-foundations-linear-algebra-package.mdx",
        legacy_lesson_dir=pkg,
        public_asset_root=pkg_pub,
        public_url_root=pkg_url,
        title="QC Foundations — linear algebra package",
        description="Change of basis, linear maps, gates, and measurement.",
        sidebar_order=3,
        ela=ela,
        force=force,
    )

    r3 = migrate_notes_lesson(
        legacy_notes=bloch_legacy / "Bloch_Sphere_Beginner_Notes.md",
        out_mdx=mod_docs / "bloch-sphere-updated-notes.mdx",
        legacy_lesson_dir=bloch_legacy,
        public_asset_root=bloch_pub,
        public_url_root=f"{url}/bloch-sphere",
        title="Bloch sphere — updated notes",
        description="Global vs relative phase, half-angle rule, and measurement on the sphere.",
        sidebar_order=4,
        ela=ela,
        force=force,
    )

    return {"module": 3, "lessons": [r1, r2, r3]}


def sync_qm_modules_public_assets(ela) -> dict:
    """Copy QM modules 01–03 public HTML and images (no MDX writes)."""
    mod_legacy = module_dir(1)
    pub1 = PUBLIC_QM / "module-01-pre-course"
    copy_and_patch_html(
        mod_legacy / "linear-algebra-lecture-with-visualizations.html",
        pub1 / "linear-algebra-lecture-with-visualizations.html",
    )
    mod2 = module_dir(2)
    pub2 = PUBLIC_QM / "module-02-mathematical-foundations-part-a"
    pub2_img = pub2 / "images"
    pub2_img.mkdir(parents=True, exist_ok=True)
    for f in (mod2 / "images").glob("*"):
        if f.is_file() and not f.name.startswith("_"):
            shutil.copy2(f, pub2_img / f.name)
    shared_img = [mod2 / "images"]
    sync_lesson_public_assets(
        legacy_notes=mod2 / "01 Mathematical Foundations Part A Notes.md",
        legacy_lesson_dir=mod2,
        public_asset_root=pub2,
        legacy_image_dirs=shared_img,
    )
    sync_lesson_public_assets(
        legacy_notes=mod2 / "02 Linear Algebra Refresher for Quantum Computing Notes.md",
        legacy_lesson_dir=mod2,
        public_asset_root=pub2,
        legacy_image_dirs=shared_img,
    )

    mod3 = module_dir(3)
    pub3 = PUBLIC_QM / "module-03-qc-foundations"
    (pub3 / "images").mkdir(parents=True, exist_ok=True)
    for f in (mod3 / "images").glob("*"):
        if f.is_file():
            shutil.copy2(f, pub3 / "images" / f.name)
    pkg = mod3 / "03 QC Foundations"
    pkg_pub = pub3 / "qc-foundations-package"
    (pkg_pub / "images").mkdir(parents=True, exist_ok=True)
    for f in (pkg / "images").glob("*"):
        if f.is_file() and not f.name.startswith("_"):
            shutil.copy2(f, pkg_pub / "images" / f.name)
    bloch_pub = pub3 / "bloch-sphere"
    bloch_legacy = mod3 / "Quantum_Notes_Updated_Bloch_Sphere"
    (bloch_pub / "images").mkdir(parents=True, exist_ok=True)
    for f in (bloch_legacy / "images").glob("*"):
        if f.is_file():
            shutil.copy2(f, bloch_pub / "images" / f.name)
    for name in ("phasor-explorer.html", "speaker-phase-corrected.html"):
        copy_and_patch_html(mod3 / "interactive" / name, pub3 / "interactive" / name)
    interactive_map = {
        "../interactive/phasor-explorer.html": "/skip",
        "../interactive/speaker-phase-corrected.html": "/skip",
    }
    sync_lesson_public_assets(
        legacy_notes=mod3 / "01 QC Foundations Part A Notes.md",
        legacy_lesson_dir=mod3,
        public_asset_root=pub3,
        embed_url_map=interactive_map,
    )
    sync_lesson_public_assets(
        legacy_notes=pkg / "03 QC Foundations.md",
        legacy_lesson_dir=pkg,
        public_asset_root=pkg_pub,
    )
    sync_lesson_public_assets(
        legacy_notes=bloch_legacy / "Bloch_Sphere_Beginner_Notes.md",
        legacy_lesson_dir=bloch_legacy,
        public_asset_root=bloch_pub,
    )
    return {"modules": "01-03", "status": "synced"}


def main() -> int:
    parser = argparse.ArgumentParser()
    add_source_root_argument(parser)
    parser.add_argument("--force", action="store_true")
    parser.add_argument(
        "--sync-assets",
        action="store_true",
        help="Copy public assets for modules 01–03 only (legacy read-only; no MDX)",
    )
    args = parser.parse_args()
    apply_source_root_from_args(args)
    exit_if_write_blocked(force=args.force)
    ela = load_ela()

    if args.sync_assets:
        print(sync_qm_modules_public_assets(ela))
        return 0

    # Course overview
    overview = DOCS / "index.md"
    write_index(
        overview,
        "Quantum Mechanics course",
        "IIT Delhi quantum computing class notes — modules 01–03 on site.",
        0,
        """Structured notes from the IIT Delhi quantum computing sequence. Modules on this site:

1. [Module 01 — Pre-Course Videos and Notes](/quantum-mechanics/module-01-pre-course/)
2. [Module 02 — Mathematical Foundations Part A](/quantum-mechanics/module-02-mathematical-foundations-part-a/)
3. [Module 03 — QC Foundations](/quantum-mechanics/module-03-qc-foundations/)

Modules 04–08 remain in the legacy archive until a later migration phase.
""",
    )
    old = DOCS / "overview.md"
    if old.is_file():
        old.unlink()

    for fn in (migrate_module_01, migrate_module_02, migrate_module_03):
        print(fn.__name__, "…")
        res = fn(ela, args.force)
        print(" ", res)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())