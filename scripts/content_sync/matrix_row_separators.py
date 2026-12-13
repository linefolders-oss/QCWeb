"""Fix doubled TeX row separators inside display math matrix environments."""

from __future__ import annotations

import re

_MATRIX_ENVS = r"(?:pmatrix|bmatrix|matrix|vmatrix|Vmatrix|smallmatrix|array)"
_BEGIN = re.compile(r"\\begin\{(" + _MATRIX_ENVS + r")\}")
_END = re.compile(r"\\end\{(" + _MATRIX_ENVS + r")\}")


def _normalize_matrix_body(body: str) -> tuple[str, int]:
    """Collapse runs of 4+ backslashes to a single TeX row separator (two backslashes)."""
    n = 0
    prev = None
    out = body
    pat = re.compile(r"\\{4,}(?!\\[4pt])")
    while out != prev:
        prev = out
        out, c = pat.subn(r"\\\\", out)
        n += c
    return out, n


def fix_matrix_doubled_row_separators_in_display_math(text: str) -> tuple[str, int]:
    """Only inside $$…$$ fences; leaves inline $…$ unchanged."""
    parts = re.split(r"(\$\$[\s\S]*?\$\$)", text)
    total = 0
    for i, seg in enumerate(parts):
        if i % 2 == 0 or not seg.startswith("$$"):
            continue
        fence = seg[:2]
        close = seg[-2:]
        inner = seg[2:-2]
        pos = 0
        chunks: list[str] = []
        while pos < len(inner):
            bm = _BEGIN.search(inner, pos)
            if not bm:
                chunks.append(inner[pos:])
                break
            chunks.append(inner[pos : bm.start()])
            env = bm.group(1)
            em = re.compile(r"\\end\{" + re.escape(env) + r"\}").search(inner, bm.end())
            if not em:
                chunks.append(inner[bm.start() :])
                break
            body = inner[bm.end() : em.start()]
            fixed, n = _normalize_matrix_body(body)
            total += n
            chunks.append(inner[bm.start() : bm.end()] + fixed + inner[em.start() : em.end()])
            pos = em.end()
        parts[i] = fence + "".join(chunks) + close
    return "".join(parts), total