#!/usr/bin/env python3
"""Unified validation orchestrator (read-only, no apply)."""

from __future__ import annotations

import argparse
import json
import subprocess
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
from content_sync.sync_state import SyncStateError, load_sync_state  # noqa: E402


def _run(cmd: list[str], *, cwd: Path | None = None) -> tuple[int, str]:
    shell = sys.platform == "win32" and cmd and cmd[0] in ("npm", "npx")
    r = subprocess.run(cmd, cwd=cwd or _ROOT, capture_output=True, text=True, shell=shell)
    out = (r.stdout or "") + (r.stderr or "")
    return r.returncode, out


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

    code, out = _run([sys.executable, str(_SCRIPTS / "verify-lesson-embed-paths.py")])
    record("lesson_embeds", code == 0, out.splitlines()[-1] if out else "")

    code, out = _run(["npx", "tsx", str(_SCRIPTS / "sync-learning-catalog.ts"), "--local-only"], cwd=_ROOT)
    record(
        "catalog_local",
        code == 0,
        "\n".join(out.splitlines()[-3:]) if out else "",
    )

    if not args.repo_only and cfg.source.exists():
        code, out = _run([sys.executable, str(_SCRIPTS / "discover-content.py"), "--json"])
        record("content_discovery", code == 0, "discovery ok" if code == 0 else out[:500])
        code, out = _run(
            [sys.executable, str(_SCRIPTS / "sync-content.py"), "--all", "--dry-run", "--json"],
        )
        record("content_plan", code in (0, 4), f"exit={code}")

    if not args.quick:
        code, out = _run(["npm", "test"], cwd=_ROOT)
        record("vitest", code == 0, f"exit={code}")
        code, out = _run([sys.executable, "-m", "unittest", "discover", "-s", "scripts/content_sync/tests", "-p", "test_*.py"], cwd=_ROOT)
        record("python_tests", code == 0, f"exit={code}")
        code, out = _run(["npm", "run", "build"], cwd=_ROOT)
        record("production_build", code == 0, f"exit={code}")
        code, out = _run([sys.executable, str(_SCRIPTS / "verify-dist-embed-assets.py")])
        record("dist_embeds", code == 0, out.splitlines()[-1] if out else "")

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
        print("=" * 60)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())