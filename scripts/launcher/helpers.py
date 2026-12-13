"""Shared helpers for the interactive ContentSync launcher (no production side effects)."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

_SCRIPTS = Path(__file__).resolve().parent.parent
PROJECT_ROOT = _SCRIPTS.parent

if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.config import get_source_config  # noqa: E402
from content_sync.mapping import load_content_map  # noqa: E402
from content_sync.paths import resolve_sync_state_path  # noqa: E402
from content_sync.source_resolver import scan_modules  # noqa: E402
from content_sync.sync_planner import SyncOpType, build_sync_plan  # noqa: E402
from content_sync.sync_state import load_sync_state  # noqa: E402
from content_sync.workflow_status import learning_workflow_status  # noqa: E402

ENV_SYNC_ALLOW = "QM_SYNC_ALLOW_PRODUCTION_APPLY"
ENV_CATALOG_ALLOW = "QM_CATALOG_ALLOW_PRODUCTION_APPLY"


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def plan_storage_dir() -> Path:
    d = PROJECT_ROOT / ".local" / "content-sync-plans"
    d.mkdir(parents=True, exist_ok=True)
    return d


def unique_plan_path(kind: str) -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    return plan_storage_dir() / f"qm-{kind}-plan-{stamp}.json"


def git_branch() -> str:
    try:
        r = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=15,
        )
        if r.returncode == 0:
            return r.stdout.strip() or "(unknown)"
    except (OSError, subprocess.TimeoutExpired):
        pass
    return "(git unavailable)"


def find_python() -> list[str]:
    """Argv prefix to run Python 3 on Windows."""
    if shutil.which("py"):
        return ["py", "-3"]
    if shutil.which("python"):
        return ["python"]
    if shutil.which("python3"):
        return ["python3"]
    return []


def find_npm() -> str | None:
    return shutil.which("npm.cmd") or shutil.which("npm")


def check_dependencies() -> list[str]:
    issues: list[str] = []
    if not find_python():
        issues.append("Python 3 is not on PATH (install Python or use the py launcher).")
    if not find_npm():
        issues.append("npm is not on PATH (install Node.js).")
    if not (PROJECT_ROOT / "package.json").is_file():
        issues.append(f"package.json not found under {PROJECT_ROOT}")
    return issues


def load_env_file_value(key: str) -> str | None:
    env_path = PROJECT_ROOT / ".env"
    if not env_path.is_file():
        return os.environ.get(key)
    for line in env_path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^([^#=]+)=(.*)$", line.strip())
        if m and m.group(1).strip() == key:
            return m.group(2).strip()
    return os.environ.get(key)


def supabase_label_from_env() -> str:
    url = load_env_file_value("PUBLIC_SUPABASE_URL")
    if not url:
        return "(no database URL configured)"
    try:
        host = url.split("//", 1)[-1].split("/")[0]
        ref = host.split(".")[0]
        return f"supabase project ref: {ref}" if ref else host
    except (IndexError, ValueError):
        return "(invalid database URL in .env)"


def build_dashboard() -> dict[str, Any]:
    config = get_source_config()
    source_ok = config.source.exists()
    state = load_sync_state()
    try:
        status = learning_workflow_status(project_root=PROJECT_ROOT)
    except Exception:
        status = {}
    pc = status.get("plan_counts") or {}
    return {
        "git_branch": git_branch(),
        "source_available": source_ok,
        "source_root": str(config.source.root),
        "baseline_exists": state is not None,
        "published_lessons": status.get("published_trackable_lessons"),
        "published_modules": status.get("published_modules"),
        "protected_lessons": pc.get("protected", 0),
        "supabase_status": "Not checked",
    }


def format_dashboard(d: dict[str, Any]) -> str:
    src = "AVAILABLE" if d["source_available"] else "UNAVAILABLE"
    baseline = "INITIALIZED" if d["baseline_exists"] else "NOT INITIALIZED"
    lessons = d.get("published_lessons")
    modules = d.get("published_modules")
    protected = d.get("protected_lessons", 0)
    lines = [
        "=" * 60,
        "          QUANTUM MECHANICS LEARNING - CONTENT SYNC",
        "=" * 60,
        "",
        f" Git Branch          : {d['git_branch']}",
        f" Source Workspace    : {src}",
        f" Sync Baseline       : {baseline}",
        f" Published Lessons   : {lessons if lessons is not None else '?'}",
        f" Published Modules   : {modules if modules is not None else '?'}",
        f" Protected Lessons   : {protected}",
        f" Supabase Status     : {d['supabase_status']}",
        "",
        "=" * 60,
    ]
    return "\n".join(lines)


def discovered_modules() -> dict[int, list[Path]]:
    config = get_source_config()
    if not config.source.exists():
        return {}
    return scan_modules(config).by_number


def list_modules_lines(by_number: dict[int, list[Path]]) -> list[str]:
    lines: list[str] = []
    for num in sorted(by_number):
        for path in sorted(by_number[num], key=lambda p: p.name):
            lines.append(f"  {num:02d}  {path.name}")
    return lines


def validate_module_number(text: str, by_number: dict[int, list[Path]]) -> int | None:
    text = text.strip()
    if not text.isdigit():
        return None
    num = int(text)
    return num if num in by_number else None


def run_npm(args: list[str], *, extra_env: dict[str, str] | None = None) -> int:
    npm = find_npm()
    if not npm:
        print("ERROR: npm not found.", file=sys.stderr)
        return 127
    env = os.environ.copy()
    if extra_env:
        env.update(extra_env)
    cmd = [npm, "run", *args]
    print()
    print(f"Running: {' '.join(cmd)}")
    print("-" * 60)
    try:
        r = subprocess.run(cmd, cwd=PROJECT_ROOT, env=env)
        return int(r.returncode or 0)
    except KeyboardInterrupt:
        print("\n(Operation cancelled.)")
        return 130


def build_sync_plan_for_scope(scope: dict[str, Any]):
    config = get_source_config()
    state_path = resolve_sync_state_path()
    return build_sync_plan(
        config,
        project_root=PROJECT_ROOT,
        state=load_sync_state(state_path),
        module=scope.get("module"),
        chapter=scope.get("chapter"),
        lesson=scope.get("lesson"),
        new_only=bool(scope.get("new_only")),
        all_entries=bool(scope.get("all")),
    )


def summarize_executable(plan) -> tuple[int, int, int]:
    ops = plan.operations
    executable = sum(1 for o in ops if o.op_type in (SyncOpType.CREATE, SyncOpType.UPDATE))
    protected = sum(1 for o in ops if o.op_type == SyncOpType.PROTECTED)
    conflicts = sum(1 for o in ops if o.op_type == SyncOpType.CONFLICT)
    return executable, protected, conflicts


def scope_to_sync_argv(scope: dict[str, Any]) -> list[str]:
    argv: list[str] = []
    if scope.get("new_only"):
        argv.append("--new-only")
    elif scope.get("lesson"):
        argv.extend(["--lesson", scope["lesson"]])
    elif scope.get("module") is not None:
        argv.extend(["--module", str(scope["module"])])
    else:
        argv.append("--all")
    return argv


def load_lesson_ownership_stats() -> dict[str, Any] | None:
    path = PROJECT_ROOT / "docs" / "audit" / "lesson-ownership.json"
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def is_dev_server_listening(port: int = 4321) -> bool:
    try:
        r = subprocess.run(
            ["netstat", "-ano"],
            capture_output=True,
            text=True,
            timeout=20,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        if r.returncode != 0:
            return False
        needle = f":{port}"
        for line in r.stdout.splitlines():
            if needle in line and "LISTENING" in line:
                return True
    except (OSError, subprocess.TimeoutExpired):
        pass
    return False


def is_content_watch_running() -> bool:
    if os.name != "nt":
        return False
    ps = (
        "Get-CimInstance Win32_Process -Filter \"Name='python.exe' OR Name='py.exe'\" | "
        "Where-Object { $_.CommandLine -match 'sync-content\\.py' -and $_.CommandLine -match '--watch' } | "
        "Select-Object -First 1"
    )
    try:
        r = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps],
            capture_output=True,
            text=True,
            timeout=30,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        return bool(r.stdout.strip())
    except (OSError, subprocess.TimeoutExpired):
        return False


def start_windows_terminal(*, title: str, inner_commands: str) -> None:
    root = str(PROJECT_ROOT)
    # `start` treats the first quoted string as the window title.
    cmdline = f'cmd /c start "{title}" cmd /k "cd /d {root} && {inner_commands}"'
    subprocess.Popen(cmdline, cwd=PROJECT_ROOT, shell=True)


def prompt_choice(prompt: str, valid: Iterable[str]) -> str:
    valid_set = {v.strip() for v in valid}
    while True:
        try:
            choice = input(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            raise KeyboardInterrupt from None
        if choice in valid_set:
            return choice
        print(f"Invalid choice. Expected one of: {', '.join(sorted(valid_set))}")


def prompt_enter(message: str = "Press Enter to return to the menu...") -> None:
    try:
        input(message)
    except (EOFError, KeyboardInterrupt):
        pass


def print_plan_summary_from_file(path: Path) -> None:
    if not path.is_file():
        print(f"Plan file not found: {path}")
        return
    doc = json.loads(path.read_text(encoding="utf-8"))
    counts = doc.get("operation_counts") or {}
    executable = doc.get("executable_operations") or []
    print()
    print("Saved plan summary")
    print("-" * 60)
    print(f"  Path              : {path}")
    print(f"  Fingerprint       : {doc.get('fingerprint', '')[:16]}…")
    print(f"  blocking          : {doc.get('blocking')}")
    print(f"  publication_ready : {doc.get('publication_ready')}")
    print(f"  create            : {counts.get('create', 0)}")
    print(f"  update            : {counts.get('update', 0)}")
    print(f"  protected         : {counts.get('protected', 0)}")
    print(f"  conflict          : {counts.get('conflict', 0)}")
    print(f"  executable ops    : {len(executable)}")
    if executable:
        print()
        print("  Lessons to publish:")
        for row in executable[:25]:
            print(f"    - {row.get('lesson_id')} ({row.get('op')})")
        if len(executable) > 25:
            print(f"    … and {len(executable) - 25} more")