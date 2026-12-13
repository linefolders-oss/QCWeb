"""Compose MDX while preserving production frontmatter and imports."""

from __future__ import annotations

import re

IMPORT_LINE_RE = re.compile(r"^import .+;\s*\n", re.MULTILINE)
FRONTMATTER_RE = re.compile(r"^---\r?\n[\s\S]*?\r?\n---\r?\n", re.MULTILINE)


def preserve_frontmatter_replace_body(existing_mdx: str, new_body: str) -> str:
    m = FRONTMATTER_RE.match(existing_mdx)
    if not m:
        return new_body.strip() + "\n"
    head = m.group(0)
    rest = existing_mdx[m.end() :]
    imports = "".join(IMPORT_LINE_RE.findall(rest))
    body = new_body.strip() + "\n"
    if imports and not imports.endswith("\n"):
        imports += "\n"
    return head + imports + ("\n" if imports else "") + body


def default_frontmatter(
    title: str,
    description: str = "",
    *,
    sidebar_order: int | None = None,
) -> str:
    desc = description or f"Lesson: {title}"
    order_block = f"sidebar:\n  order: {sidebar_order}\n" if sidebar_order is not None else ""
    return (
        "---\n"
        f"title: {title}\n"
        f"description: {desc}\n"
        f"{order_block}"
        "---\n\n"
        "import LessonEmbed from '../../../../components/LessonEmbed.astro';\n\n"
    )


def default_module_index_frontmatter(title: str, module_order: int) -> str:
    return (
        "---\n"
        f'title: "{title}"\n'
        f"description: Module index\n"
        f"sidebar:\n"
        f"  order: {module_order}\n"
        f"learning:\n"
        f"  trackProgress: false\n"
        "---\n\n"
        f"# {title}\n\n"
        "Published lessons in this module are listed in the sidebar.\n"
    )