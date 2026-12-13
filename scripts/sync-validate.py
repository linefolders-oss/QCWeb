#!/usr/bin/env python3
"""Unified validation orchestrator (read-only, no apply)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
_ROOT = _SCRIPTS.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.cli_bootstrap import add_source_root_argument, apply_source_root_from_args  # noqa: E402
from content_sync.config import get_source_config  # noqa: E402
from content_sync.content_registry import load_registry  # noqa: E402
from content_sync.navigation_report import navigation_diagnostics  # noqa: E402
from content_sync.paths import resolve_registry_path, resolve_sync_state_path  # noqa: E402
from content_sync.subprocess_io import CapturedProcess, npm_shell_command, run_captured  # noqa: E402
from content_sync.sync_state import SyncStateError, load_sync_state  # noqa: E402


def _run(cmd: list[str], *, cwd: Path | None = None) -> CapturedProcess:
    shell_cmd, use_shell = npm_shell_command(cmd)
    return run_captured(shell_cmd, cwd=cwd or _ROOT, shell=use_shell)


def _decode_failure(warnings: list[str]) -> bool:
    return any("replacement character" in w.lower() for w in warnings)


def _step_ok(proc: CapturedProcess, *, exit_ok: int | tuple[int, ...] = 0) -> bool:
    if proc.launch_error or _decode_failure(proc.decode_warnings):
        return False
    codes = exit_ok if isinstance(exit_ok, tuple) else (exit_ok,)
    return proc.returncode in codes


def _detail(proc: CapturedProcess, *, tail_lines: int = 3) -> str:
    if proc.launch_error:
        return proc.failure_reason()
    out = proc.combined_output.strip()
    if proc.decode_warnings:
        prefix = "; ".join(proc.decode_warnings)
        if not out:
            return prefix
        return f"{prefix}\n{out}"
    if not out:
        return proc.failure_reason() if proc.returncode != 0 else ""
    lines = out.splitlines()
    if tail_lines and len(lines) > tail_lines:
        return "\n".join(lines[-tail_lines:])
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate content sync toolchain (no writes).")
    add_source_root_argument(parser)
    parser.add_argument("--quick", action="store_true", help="Skip full test suite and production build.")
    parser.add_argument("--repo-only", action="store_true", help="Do not require Linefolders source.")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    apply_source_root_from_args(args)

    results: list[dict] = []
    failed = False

    def record(name: str, ok: bool, detail: str = "") -> None:
        nonlocal failed
        if not ok:
            failed = True
        results.append({"step": name, "ok": ok, "detail": detail.strip()[:2000]})

    cfg = get_source_config()
    if args.repo_only:
        record("source_optional", True, "repo-only mode")
    else:
        record("source_root", cfg.source.exists(), str(cfg.source.root))

    try:
        state = load_sync_state()
        if state is None:
            record("sync_baseline", True, "not initialized (expected until first --init-baseline --apply)")
        else:
            record("sync_state", True, str(resolve_sync_state_path()))
    except SyncStateError as exc:
        record("sync_state", False, str(exc))

    reg = load_registry(resolve_registry_path())
    record("registry_schema", reg.get("schema") == "qm-registered-content", f"entries={len(reg.get('entries', []))}")

    diag = navigation_diagnostics(project_root=_ROOT)
    trackable = diag.get("published_trackable_lessons") or diag.get(
        "published_trackable_lessons_baseline"
    )
    record("navigation", trackable == 64, f"trackable={trackable}")

    proc = _run([sys.executable, str(_SCRIPTS / "verify-lesson-embed-paths.py")])
    record("lesson_embeds", _step_ok(proc), _detail(proc, tail_lines=1))

    proc = _run(
        [
            "node",
            str(_SCRIPTS / "audit" / "compile_mdx_check.mjs"),
            str(_ROOT / "src" / "content" / "docs"),
            "--strict",
        ],
    )
    record("mdx_katex", _step_ok(proc), _detail(proc, tail_lines=5))

    proc = _run(["npx", "tsx", str(_SCRIPTS / "sync-learning-catalog.ts"), "--local-only"], cwd=_ROOT)
    record("catalog_local", _step_ok(proc), _detail(proc))

    if not args.repo_only and cfg.source.exists():
        proc = _run([sys.executable, str(_SCRIPTS / "discover-content.py"), "--json"])
        disc_ok = _step_ok(proc)
        record(
            "content_discovery",
            disc_ok,
            "discovery ok" if disc_ok else _detail(proc)[:500],
        )
        proc = _run(
            [sys.executable, str(_SCRIPTS / "sync-content.py"), "--all", "--dry-run", "--json"],
        )
        record("content_plan", _step_ok(proc, exit_ok=(0, 4)), f"exit={proc.returncode}")

    if not args.quick:
        proc = _run(["npm", "test"], cwd=_ROOT)
        record("vitest", _step_ok(proc), _detail(proc) or f"exit={proc.returncode}")

        proc = _run(
            [
                sys.executable,
                str(_SCRIPTS / "content_sync" / "tests" / "run_guarded_suite.py"),
            ],
            cwd=_ROOT,
        )
        record("python_tests", _step_ok(proc), _detail(proc) or f"exit={proc.returncode}")

        proc = _run(["npm", "run", "build"], cwd=_ROOT)
        record("production_build", _step_ok(proc), _detail(proc) or f"exit={proc.returncode}")

        proc = _run([sys.executable, str(_SCRIPTS / "verify-dist-embed-assets.py")])
        record("dist_embeds", _step_ok(proc), _detail(proc, tail_lines=1))

    payload = {"quick": args.quick, "repo_only": args.repo_only, "results": results, "passed": not failed}
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print("=" * 60)
        print("SYNC VALIDATE", "(quick)" if args.quick else "(full)")
        print("=" * 60)
        for row in results:
            mark = "OK" if row["ok"] else "FAIL"
            print(f"  [{mark}] {row['step']}")
            if row.get("detail") and not row["ok"]:
                for line in row["detail"].splitlines()[:5]:
                    print(f"        {line}")
        print("=" * 60)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())