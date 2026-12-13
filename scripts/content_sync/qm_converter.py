"""Quantum mechanics lesson Markdown → MDX body transforms (pure functions)."""

from __future__ import annotations

import json
import re
from pathlib import Path

from content_sync.matrix_row_separators import fix_matrix_doubled_row_separators_in_display_math
from content_sync.markdown_converter import (
    apply_essence_math_pipeline,
    estimate_min_height,
    fix_boxed_identifier_colon,
    fix_det_bracket_syntax,
    normalize_single_line_display_math,
    shorten_hat_macros,
    strip_learner_pdf_txt,
    strip_obsolete_embed_instructions,
)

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


def convert_latex_display_delimiters(text: str) -> str:
    """Map \\[ / \\] to $$ fences without breaking LaTeX line breaks (\\\\[4pt])."""
    text = re.sub(r"(?<!\\)\\\[", "\n$$\n", text)
    text = re.sub(r"(?<!\\)\\\]", "\n$$\n", text)
    return text


def apply_qm_math_pipeline(text: str) -> str:
    from content_sync.unicode_math_normalization import normalize_unicode_math_in_markdown

    text = convert_latex_display_delimiters(text)
    text = text.replace("\\(", "$").replace("\\)", "$")
    text = shorten_hat_macros(text)
    text = fix_boxed_identifier_colon(text)
    text = fix_det_bracket_syntax(text)
    text = normalize_unicode_math_in_markdown(text)
    text = normalize_single_line_display_math(text, promote_inline=False)
    text, _ = fix_matrix_doubled_row_separators_in_display_math(text)
    return text


def escape_lt_before_digits_in_prose(text: str) -> str:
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


def sanitize_for_mdx(text: str) -> str:
    text = re.sub(r"<!-- markdownlint-disable MD033 -->\s*\n?", "", text)
    text = re.sub(r"<!-- markdownlint-enable MD033 -->\s*\n?", "", text)
    text = re.sub(r"[ \t]*<!-- markdownlint-disable-line MD024 -->[ \t]*", "", text)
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
            # GFM splits cells on any '|', including inside $…$; \vert renders identically.
            for i in range(1, len(parts), 2):
                parts[i] = re.sub(r"(?<!\\)\|", r"\\vert ", parts[i])
            line = "".join(parts)
        fixed_lines.append(line)
    text = "\n".join(fixed_lines) + ("\n" if text.endswith("\n") else "")
    text = strip_obsolete_embed_instructions(text)
    return strip_learner_pdf_txt(text)


def public_url_for_embed_path(public_url_root: str, src_rel: str) -> str:
    """Map iframe/link paths; avoid /assets/assets/ when root is a shared module assets folder."""
    clean = "/".join(
        p for p in Path(src_rel.replace("\\", "/")).parts if p not in ("..", ".", "")
    )
    root = public_url_root.rstrip("/")
    if clean.startswith("assets/") and root.split("/")[-1] == "assets":
        clean = clean[len("assets/") :]
    return f"{root}/{clean}"


def _assets_href_prefix(public_url_root: str) -> str:
    """Avoid /assets/assets/ when lessons map to a shared module assets root."""
    root = public_url_root.rstrip("/")
    if root.endswith("/assets"):
        return f"{root}/"
    return f"{root}/assets/"


def rewrite_images(text: str, public_img_prefix: str, public_url_root: str = "") -> str:
    text = text.replace("](../images/", f"]({public_img_prefix}/")
    text = text.replace("](../../images/", f"]({public_img_prefix}/")
    text = text.replace("](images/", f"]({public_img_prefix}/")
    if public_url_root:
        text = text.replace("](assets/", f"]({_assets_href_prefix(public_url_root)}")
    return text


def rewrite_animation_links(text: str, public_url_root: str) -> str:
    text = text.replace("](../animations/", f"]({public_url_root}/animations/")
    text = text.replace("](../../animations/", f"]({public_url_root}/animations/")
    text = text.replace("](animations/", f"]({public_url_root}/animations/")
    return text


def collect_images(text: str) -> set[str]:
    found: set[str] = set()
    for pat in IMG_PATTERNS:
        found.update(pat.findall(text))
    return found


def convert_qm_lesson_body(
    text: str,
    *,
    public_url_root: str,
    embed_url_map: dict[str, str] | None = None,
    link_rewrites: list[tuple[re.Pattern[str], str]] | None = None,
    embed_animation_links: bool = False,
) -> tuple[str, int]:
    public_img = f"{public_url_root}/images"
    text = rewrite_images(text, public_img, public_url_root)
    text = apply_qm_math_pipeline(text)

    embed_count = 0
    if embed_animation_links:
        text, link_embeds = inject_linked_animation_embeds(text, public_url_root)
        embed_count += link_embeds

    text = rewrite_animation_links(text, public_url_root)

    def iframe_repl(m: re.Match[str]) -> str:
        nonlocal embed_count
        src_rel = m.group("src").strip().replace("\\", "/")
        title_t = (m.group("title") or "").strip()
        if not title_t:
            title_t = (
                Path(src_rel).name.replace("_", " ").replace("-", " ").replace(".html", "").title()
            )
        if embed_url_map and src_rel in embed_url_map:
            page_url = embed_url_map[src_rel]
        else:
            page_url = public_url_for_embed_path(public_url_root, src_rel)
        h = estimate_min_height(Path(page_url).name, title_t)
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

    def bq_repl(m: re.Match[str]) -> str:
        nonlocal embed_count
        block = m.group(1)
        file = m.group("file").strip()
        nice = file.replace("_", " ").replace(".html", "").title()
        url = f"{public_url_root}/animations/{file}"
        h = max(estimate_min_height(file, nice), 620)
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
    return text, embed_count


def inject_linked_animation_embeds(text: str, public_url_root: str) -> tuple[str, int]:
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
        h = estimate_min_height(file, title)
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