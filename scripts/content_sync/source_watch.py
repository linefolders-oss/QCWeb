"""Preview-only watch mode for Linefolders source (polling, debounced)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import signal
import sys
import time
from pathlib import Path
from typing import Any

from content_sync.config import ENV_SOURCE_ROOT, get_source_config
from content_sync.sync_planner import SyncOpType, build_sync_plan
from content_sync.sync_report import summarize_plan
from content_sync.sync_state import load_sync_state
from content_sync.paths import resolve_sync_state_path

_PROJECT = Path(__file__).resolve().parents[2]

IGNORE_DIR_NAMES = {
    ".git",
    "node_modules",
    "dist",
    ".astro",
    "__pycache__",
    ".sync_backups",
}
IGNORE_SUFFIXES = (".tmp", "~", ".swp", ".bak")
IGNORE_PREFIXES = (".#", "#")


def _is_ignored(path: Path) -> bool:
    name = path.name
    if name.startswith(IGNORE_PREFIXES):
        return True
    if name.endswith(IGNORE_SUFFIXES):
        return True
    for part in path.parts:
        if part in IGNORE_DIR_NAMES:
            return True
    return False


def watch_roots(config) -> list[Path]:
    root = config.source.root
    rels = ["BasicMaths", "ClassNotes", "MyNotes", "embed"]
    out: list[Path] = []
    for rel in rels:
        p = root / rel.replace("/", os.sep)
        if p.is_dir():
            out.append(p)
    return out


def _file_sig(path: Path) -> str | None:
    try:
        st = path.stat()
        if not path.is_file():
            return None
        return f"{st.st_mtime_ns}:{st.st_size}"
    except OSError:
        return None


def _scan_signatures(roots: list[Path]) -> dict[str, str]:
    sigs: dict[str, str] = {}
    for root in roots:
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in IGNORE_DIR_NAMES and not d.startswith(".")]
            base = Path(dirpath)
            if _is_ignored(base):
                continue
            for fn in filenames:
                p = base / fn
                if _is_ignored(p):
                    continue
                low = fn.lower()
                if not (
                    low.endswith((".md", ".html", ".htm", ".svg", ".png", ".jpg", ".jpeg", ".gif", ".css", ".js"))
                ):
                    continue
                sig = _file_sig(p)
                if sig:
                    sigs[str(p.resolve())] = sig
    return sigs


def _stable_read(path: Path, attempts: int = 5) -> bool:
    prev = None
    for _ in range(attempts):
        sig = _file_sig(path)
        if sig is None:
            return False
        if sig == prev:
            return True
        prev = sig
        time.sleep(0.05)
    return True


def _infer_scope(changed: list[Path], source_root: Path) -> dict[str, Any]:
    import re

    modules: set[int] = set()
    chapters: set[int] = set()
    for p in changed:
        try:
            rel = p.relative_to(source_root).as_posix()
        except ValueError:
            continue
        m = re.search(r"ClassNotes/(\d+)\s", rel) or re.search(r"ClassNotes/(\d+)[-/]", rel)
        if m:
            modules.add(int(m.group(1)))
        c = re.search(r"Essence of linear algebra/(\d+)", rel, re.I)
        if c:
            chapters.add(int(c.group(1)))
    scope: dict[str, Any] = {"all": not modules and not chapters}
    if len(modules) == 1:
        scope = {"module": next(iter(modules))}
    elif len(chapters) == 1:
        scope = {"chapter": next(iter(chapters))}
    elif modules:
        scope = {"module": sorted(modules)[0], "note": "multiple_modules_detected"}
    return scope


def _print_preview(plan, config, elapsed: float) -> None:
    summary = summarize_plan(plan)
    ops = summary["operations"]
    print()
    print("=" * 60)
    print("WATCH PREVIEW (no writes)")
    print("=" * 60)
    print(f"Source: {config.source.root}")
    print(f"Elapsed: {elapsed:.2f}s")
    print(f"create={ops.get('create',0)} update={ops.get('update',0)} "
          f"protected={ops.get('protected',0)} conflict={ops.get('conflict',0)}")
    print(f"publication_ready={summary['publication_ready']} blocking={summary['blocking']}")
    for op in plan.operations:
        if op.op_type in (SyncOpType.CREATE, SyncOpType.UPDATE, SyncOpType.CONFLICT):
            print(f"  {op.lesson_id}: {op.op_type.value} — {op.reason}")
    print("=" * 60)


def run_watch(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--debounce-ms", type=int, default=800)
    parser.add_argument("--poll-ms", type=int, default=1500)
    parser.add_argument("--source-root", type=str, default=None)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--project-root", type=str, default=None)
    parser.add_argument("--state-file", type=str, default=None)
    args, _ = parser.parse_known_args(argv or [])

    config = get_source_config(args.source_root)
    if not config.source.exists():
        print(f"Source not available: {config.source.root}", file=sys.stderr)
        return 4

    project_root = Path(args.project_root) if args.project_root else _PROJECT
    state_path = Path(args.state_file) if args.state_file else resolve_sync_state_path()
    roots = watch_roots(config)
    if not roots:
        print("No watch roots found under source.", file=sys.stderr)
        return 4

    debounce_s = max(0.2, args.debounce_ms / 1000.0)
    poll_s = max(0.5, args.poll_ms / 1000.0)

    shutting_down = False

    def _handle_sig(*_):  # noqa: ANN001
        nonlocal shutting_down
        shutting_down = True

    signal.signal(signal.SIGINT, _handle_sig)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _handle_sig)

    print("Watch mode: preview-only (Ctrl+C to stop)")
    print(f"Roots: {', '.join(str(r) for r in roots)}")
    print(f"Debounce: {args.debounce_ms}ms | Poll: {args.poll_ms}ms")

    baseline = _scan_signatures(roots)
    pending_changes: set[str] = set()
    last_event = 0.0
    scan_in_progress = False
    queued_rescan = False

    def run_plan(changed_paths: list[Path]) -> None:
        nonlocal scan_in_progress, queued_rescan
        if scan_in_progress:
            queued_rescan = True
            return
        scan_in_progress = True
        try:
            for p in changed_paths:
                if p.is_file():
                    _stable_read(p)
            scope = _infer_scope(changed_paths, config.source.root)
            t0 = time.perf_counter()
            plan = build_sync_plan(
                config,
                project_root=project_root,
                state=load_sync_state(state_path),
                module=scope.get("module"),
                chapter=scope.get("chapter"),
                new_only=False,
                all_entries=scope.get("all", False),
            )
            elapsed = time.perf_counter() - t0
            if args.json:
                print(json.dumps({"watch": True, "scope": scope, "plan": summarize_plan(plan)}, indent=2))
            else:
                _print_preview(plan, config, elapsed)
        finally:
            scan_in_progress = False
            if queued_rescan:
                queued_rescan = False
                pending_changes.add("__rescan__")

    while not shutting_down:
        time.sleep(poll_s)
        current = _scan_signatures(roots)
        changed_keys = [k for k, v in current.items() if baseline.get(k) != v]
        new_keys = [k for k in current if k not in baseline]
        removed = [k for k in baseline if k not in current]
        if changed_keys or new_keys or removed:
            for k in changed_keys + new_keys + removed:
                pending_changes.add(k)
            baseline = current
            last_event = time.time()

        if pending_changes and (time.time() - last_event) >= debounce_s:
            paths = [Path(p) for p in pending_changes if p != "__rescan__"]
            pending_changes.clear()
            if paths or queued_rescan:
                run_plan(paths)
    print("\nWatch stopped.")
    return 0