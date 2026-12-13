"""Run the MDX + KaTeX compile checker (strict by default)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
_CHECKER = _ROOT / "scripts" / "audit" / "compile_mdx_check.mjs"


def run_mdx_compile_check(
    paths: list[Path],
    *,
    strict: bool = True,
    cwd: Path | None = None,
) -> tuple[bool, dict]:
    """Return (ok, summary_json)."""
    if not _CHECKER.is_file():
        return False, {"error": f"missing checker: {_CHECKER}"}
    cmd = ["node", str(_CHECKER), *[str(p) for p in paths]]
    if strict:
        cmd.append("--strict")
    env = {**os.environ}
    if strict:
        env["QM_MDX_CHECK_STRICT"] = "1"
    proc = subprocess.run(
        cmd,
        cwd=str(cwd or _ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    summary: dict = {"returncode": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr}
    return proc.returncode == 0, summary


def check_mdx_text(
    mdx_body: str,
    *,
    label: str = "preview.mdx",
    strict: bool = True,
) -> tuple[bool, str]:
    """Compile a single MDX body in a temp file; return (ok, detail)."""
    import tempfile

    with tempfile.TemporaryDirectory(prefix="qm-mdx-check-") as tmp:
        path = Path(tmp) / label
        path.write_text(mdx_body, encoding="utf-8")
        ok, summary = run_mdx_compile_check([path], strict=strict, cwd=_ROOT)
        detail = summary.get("stdout", "") + summary.get("stderr", "")
        return ok, detail.strip()