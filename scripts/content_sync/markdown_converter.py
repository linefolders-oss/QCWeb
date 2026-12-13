"""
Pure Markdown → MDX body transforms (no filesystem I/O).

Extracted from legacy migration scripts for reuse and testing.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Callable

IMAGE_RE = re.compile(r"!\[[^\]]*\]\(\.\./images/([^)]+)\)")

IFRAME_BLOCK_RE = re.compile(
    r"<iframe\s+data-qm-embed\b.*?"
    r'src="\.\./animations/(?P<file>[^"?]+)(?:\?[^"]*)?"\s*'
    r'.*?title="(?P<title>[^"]+)"\s*'
    r".*?</iframe>\s*"
    r'<p><a href="\.\./animations/[^"]+">[^<]+</a>[^<]*</p>',
    re.DOTALL | re.IGNORECASE,
)


def normalize_single_line_display_math(text: str, *, promote_inline: bool = True) -> str:
    def repl(m: re.Match[str]) -> str:
        inner = m.group(1).strip()
        if "\n" in inner or len(inner) > 220:
            return m.group(0)
        return f"$${inner}$$"

    text = re.sub(r"(?<!\$)\$\$([^\n$]+?)\$\$(?!\$)", repl, text)
    return promote_inline_math_with_braces(text) if promote_inline else text


def fix_boxed_identifier_colon(text: str) -> str:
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
    text = re.sub(
        r"\\det\(\[([^\]]+)\]\)",
        lambda m: f"\\det\\left([{m.group(1)}]\\right)",
        text,
    )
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
    def repl(m: re.Match[str]) -> str:
        body = " ".join(m.group(1).split())
        return f"$${body}$$"

    return re.sub(
        r"\$\$\s*\n(\\boxed\{[^$]*?)\n\s*([^$\n]+)\n\$\$",
        repl,
        text,
    )


def collapse_single_line_display_blocks(text: str) -> str:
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
    text = re.sub(r"\$\$\s*\n\s*\n+", "$$\n", text)
    text = re.sub(r"\n\s*\n+\s*\$\$", "\n$$", text)
    return text


def promote_inline_math_with_braces(text: str) -> str:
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


def apply_essence_math_pipeline(text: str) -> str:
    from content_sync.unicode_math_normalization import normalize_unicode_math_in_markdown

    text = shorten_hat_macros(text)
    text = fix_boxed_identifier_colon(text)
    text = fix_det_bracket_syntax(text)
    text = normalize_unicode_math_in_markdown(text)
    text = normalize_single_line_display_math(text)
    text = tighten_display_math_fences(text)
    text = collapse_single_line_display_blocks(text)
    text = collapse_boxed_multiline_math(text)
    return text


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


def convert_essence_iframes_to_embeds(
    text: str,
    anim_url_prefix: str,
) -> tuple[str, int, list[str]]:
    anim_files: list[str] = []

    def replace_iframe(m: re.Match[str]) -> str:
        file = m.group("file").strip()
        title = m.group("title").strip()
        anim_files.append(file)
        h = estimate_min_height(file, title)
        title_prop = f"title={json.dumps(title)}"
        return (
            f"<LessonEmbed\n"
            f'  src="{anim_url_prefix}/{file}"\n'
            f"  {title_prop}\n"
            f"  minHeight={{{h}}}\n"
            f"/>"
        )

    text, embed_count = IFRAME_BLOCK_RE.subn(replace_iframe, text)
    return text, embed_count, anim_files


def strip_obsolete_embed_instructions(text: str) -> str:
    try:
        from strip_obsolete_embed_instructions import strip_obsolete_learner_embed_instructions

        return strip_obsolete_learner_embed_instructions(text)
    except ImportError:
        return text


def strip_learner_pdf_txt(text: str) -> str:
    try:
        from strip_learner_pdf_txt import strip_learner_pdf_txt_references

        return strip_learner_pdf_txt_references(text)
    except ImportError:
        return text


@dataclass(frozen=True)
class EssenceConvertContext:
    chapter_slug: str
    img_url_prefix: str
    anim_url_prefix: str


def convert_essence_markdown_body(
    text: str,
    ctx: EssenceConvertContext,
    *,
    legacy_images_dir_exists: Callable[[str], bool] | None = None,
) -> tuple[str, dict[str, int]]:
    """Convert essence chapter Markdown body (no frontmatter)."""
    images = sorted(set(IMAGE_RE.findall(text)))
    if legacy_images_dir_exists:
        for img in images:
            if not legacy_images_dir_exists(img):
                raise FileNotFoundError(f"Missing image reference: {img}")

    text = text.replace("../images/", f"{ctx.img_url_prefix}/")
    text = apply_essence_math_pipeline(text)
    text, embed_count, anim_files = convert_essence_iframes_to_embeds(text, ctx.anim_url_prefix)
    text = strip_obsolete_embed_instructions(text)

    stats = {
        "images": len(images),
        "embeds": embed_count,
        "animations": len(set(anim_files)),
    }
    return text, stats