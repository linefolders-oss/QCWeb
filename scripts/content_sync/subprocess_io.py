"""Cross-platform subprocess capture with reliable Unicode handling."""

from __future__ import annotations

import os
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence


@dataclass(frozen=True)
class CapturedProcess:
    """Result of a captured subprocess invocation."""

    returncode: int
    stdout: str
    stderr: str
    decode_warnings: list[str] = field(default_factory=list)
    launch_error: str | None = None

    @property
    def combined_output(self) -> str:
        return (self.stdout or "") + (self.stderr or "")

    @property
    def ok(self) -> bool:
        return self.launch_error is None and self.returncode == 0

    def failure_reason(self) -> str:
        if self.launch_error:
            return f"subprocess launch failed: {self.launch_error}"
        parts: list[str] = []
        if self.decode_warnings:
            parts.append("; ".join(self.decode_warnings))
        if self.returncode != 0:
            parts.append(f"exit code {self.returncode}")
        tail = self.combined_output.strip().splitlines()
        if tail:
            parts.append(tail[-1])
        return " | ".join(parts) if parts else "subprocess failed"


def child_process_env(base: dict[str, str] | None = None) -> dict[str, str]:
    """Environment for child Python/Node tools: UTF-8 without requiring chcp 65001."""
    env = dict(base if base is not None else os.environ)
    env.setdefault("PYTHONUTF8", "1")
    env.setdefault("PYTHONIOENCODING", "utf-8")
    return env


def decode_subprocess_bytes(data: bytes | None) -> tuple[str, list[str]]:
    if not data:
        return "", []
    try:
        return data.decode("utf-8"), []
    except UnicodeDecodeError:
        pass
    if sys.platform == "win32":
        try:
            return data.decode("cp1252"), [
                "subprocess output decoded as Windows-1252 (not valid UTF-8)"
            ]
        except UnicodeDecodeError:
            pass
    text = data.decode("utf-8", errors="replace")
    replaced = text.count("\ufffd")
    msg = "subprocess output decoded as UTF-8 with replacement characters"
    if replaced:
        msg += f" ({replaced} replacement(s))"
    return text, [msg]


def run_captured(
    cmd: Sequence[str],
    *,
    cwd: Path | str | None = None,
    shell: bool = False,
    timeout: float | None = None,
    env: dict[str, str] | None = None,
) -> CapturedProcess:
    """Run a command and capture stdout/stderr as Unicode strings."""
    merged_env = child_process_env(env)
    try:
        completed = subprocess.run(
            list(cmd),
            cwd=str(cwd) if cwd is not None else None,
            capture_output=True,
            shell=shell,
            timeout=timeout,
            env=merged_env,
        )
    except subprocess.TimeoutExpired as exc:
        stdout, w_out = decode_subprocess_bytes(exc.stdout)
        stderr, w_err = decode_subprocess_bytes(exc.stderr)
        return CapturedProcess(
            returncode=-1,
            stdout=stdout,
            stderr=stderr,
            decode_warnings=w_out + w_err + [f"subprocess timed out after {timeout}s"],
            launch_error=f"timeout after {timeout}s",
        )
    except OSError as exc:
        return CapturedProcess(
            returncode=-1,
            stdout="",
            stderr="",
            launch_error=str(exc),
        )

    stdout, w_out = decode_subprocess_bytes(completed.stdout)
    stderr, w_err = decode_subprocess_bytes(completed.stderr)
    return CapturedProcess(
        returncode=completed.returncode,
        stdout=stdout,
        stderr=stderr,
        decode_warnings=w_out + w_err,
    )


def npm_shell_command(cmd: list[str]) -> tuple[list[str], bool]:
    """On Windows, npm must often run under shell when invoked as a bare command."""
    if sys.platform == "win32" and cmd and cmd[0] in ("npm", "npx"):
        return cmd, True
    return cmd, False