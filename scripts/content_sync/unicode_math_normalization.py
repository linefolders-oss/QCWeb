"""Normalize Unicode mathematical symbols inside LaTeX math delimiters only."""

from __future__ import annotations

import re

UNICODE_MINUS = "\u2212"  # MINUS SIGN

# Display / inline operators → LaTeX (order: longer tokens first where relevant).
UNICODE_OPERATOR_MAP: dict[str, str] = {
    "×": r"\times",
    "÷": r"\div",
    "≤": r"\leq",
    "≥": r"\geq",
    "≠": r"\neq",
    "±": r"\pm",
    "∞": r"\infty",
    "·": r"\cdot",
    "−": "-",  # minus sign → ASCII hyphen (safe inside math)
}

UNICODE_SUPERSCRIPT_DIGITS = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")
UNICODE_SUBSCRIPT_DIGITS = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")

MATH_SEGMENT_RE = re.compile(r"(\$\$[\s\S]*?\$\$|\$[^\n$]+\$)")
CODE_FENCE_RE = re.compile(r"(^```[^\n]*\n[\s\S]*?^```\s*$)", re.MULTILINE)
TEXT_COMMAND_RE = re.compile(
    r"\\(text|mathrm|textrm|mathbf|textit|operatorname)\{",
)

OPERATOR_SPLIT_RE = re.compile(
    r"(\s*(?:×|÷|≤|≥|≠|±|∞|·)\s*)",
)


def _read_braced_group(source: str, open_index: int) -> tuple[str, int]:
    """Return (inner, index after closing `}`) given `open_index` points at `{`."""
    depth = 0
    i = open_index
    while i < len(source):
        ch = source[i]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return source[open_index + 1 : i], i + 1
        elif ch == "\\" and i + 1 < len(source):
            i += 1
        i += 1
    return source[open_index + 1 :], len(source)


def _split_text_command_inner(inner: str) -> str | None:
    """Split \\text{...} on Unicode operators → \\text{a}\\times\\text{b} fragments."""
    if not OPERATOR_SPLIT_RE.search(inner):
        return None
    parts = OPERATOR_SPLIT_RE.split(inner)
    out: list[str] = []
    for idx, part in enumerate(parts):
        if idx % 2 == 1:
            sym = part.strip()
            latex = UNICODE_OPERATOR_MAP.get(sym)
            if latex:
                out.append(latex)
            else:
                out.append(part)
        elif part:
            out.append(f"\\text{{{part}}}")
    return "".join(out)


def _rewrite_text_commands(math: str) -> str:
    out: list[str] = []
    i = 0
    while i < len(math):
        match = TEXT_COMMAND_RE.match(math, i)
        if not match:
            out.append(math[i])
            i += 1
            continue
        cmd = match.group(1)
        brace = match.end() - 1
        inner, j = _read_braced_group(math, brace)
        split = _split_text_command_inner(inner)
        if split is not None:
            out.append(split)
        else:
            out.append(f"\\{cmd}{{{inner}}}")
        i = j
    return "".join(out)


def _replace_unicode_superscripts(math: str) -> str:
    """Digit-only superscript runs: 10¹⁵ → 10^{15}."""

    def repl(m: re.Match[str]) -> str:
        digits = m.group(0).translate(UNICODE_SUPERSCRIPT_DIGITS)
        return f"^{{{digits}}}"

    return re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹]+", repl, math)


def _replace_unicode_subscripts(math: str) -> str:
    """Unambiguous subscripts on a single letter: x₀ → x_{0}."""

    def repl(m: re.Match[str]) -> str:
        base = m.group(1)
        digits = m.group(2).translate(UNICODE_SUBSCRIPT_DIGITS)
        return f"{base}_{{{digits}}}"

    return re.sub(r"([A-Za-z])([₀₁₂₃₄₅₆₇₈₉]+)", repl, math)


def normalize_math_latex(math: str) -> str:
    """Normalize Unicode inside a single math fragment (including $ delimiters)."""
    if len(math) < 2:
        return math
    if math.startswith("$$") and math.endswith("$$"):
        fence, inner, close = "$$", math[2:-2], "$$"
    elif math.startswith("$") and math.endswith("$"):
        fence, inner, close = "$", math[1:-1], "$"
    else:
        return math

    inner = _rewrite_text_commands(inner)
    for uchar, latex in UNICODE_OPERATOR_MAP.items():
        inner = inner.replace(uchar, latex)
    inner = _replace_unicode_superscripts(inner)
    inner = _replace_unicode_subscripts(inner)
    return f"{fence}{inner}{close}"


def normalize_unicode_math_in_markdown(text: str) -> str:
    """Apply math-only normalization; skip fenced code, inline code, and prose."""
    parts = CODE_FENCE_RE.split(text)
    out: list[str] = []
    for idx, segment in enumerate(parts):
        if idx % 2 == 1:
            out.append(segment)
            continue
        subparts = MATH_SEGMENT_RE.split(segment)
        for j, piece in enumerate(subparts):
            if j % 2 == 1:
                out.append(normalize_math_latex(piece))
            else:
                out.append(piece)
    return "".join(out)