#!/usr/bin/env python3
"""Interactive Windows-friendly launcher for content synchronization workflows."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

_LAUNCHER = Path(__file__).resolve().parent
if str(_LAUNCHER) not in sys.path:
    sys.path.insert(0, str(_LAUNCHER))

from helpers import (  # noqa: E402
    ENV_CATALOG_ALLOW,
    ENV_SYNC_ALLOW,
    build_dashboard,
    build_sync_plan_for_scope,
    check_dependencies,
    clear_screen,
    discovered_modules,
    format_dashboard,
    is_content_watch_running,
    is_dev_server_listening,
    list_modules_lines,
    load_env_file_value,
    load_lesson_ownership_stats,
    plan_storage_dir,
    print_plan_summary_from_file,
    prompt_choice,
    prompt_enter,
    run_npm,
    scope_to_sync_argv,
    start_windows_terminal,
    summarize_executable,
    supabase_label_from_env,
    unique_plan_path,
    validate_module_number,
)

# Re-export for tests
from content_sync.config import get_source_config  # noqa: E402
from content_sync.mapping import load_content_map  # noqa: E402


MENU = """
  CONTENT SYNCHRONIZATION
  ----------------------------------------------------------
   1. Preview all content changes
   2. Watch for content changes
   3. Display synchronization status
   4. Preview a specific module
   5. Discover new lessons
   6. Review synchronization conflicts
   7. Apply reviewed content changes

  APPLICATION
  ----------------------------------------------------------
   8. Validate application (Quick)
   9. Validate application (Full)
  10. Start learning website
  11. Build application
  12. Start website with content monitoring

  SUPABASE CATALOGUE
  ----------------------------------------------------------
  13. Preview local catalogue
  14. Preview database catalogue changes
  15. Apply reviewed catalogue changes

  MAINTENANCE
  ----------------------------------------------------------
  16. Preview synchronization baseline
  17. Initialize synchronization baseline
  18. Display navigation report

   0. Exit

============================================================
Enter your choice:
"""


def require_source_available() -> bool:
    config = get_source_config()
    if config.source.exists():
        return True
    print()
    print("WARNING: Linefolders source workspace is not available.")
    print(f"  Expected: {config.source.root}")
    print("Some operations need the source directory. Continue only if that is intentional.")
    try:
        yn = prompt_choice("Continue anyway? (y/N): ", {"y", "Y", "n", "N", ""})
    except KeyboardInterrupt:
        return False
    return yn.lower() == "y"


def run_with_pause(run_fn) -> None:
    try:
        code = run_fn()
    except KeyboardInterrupt:
        print("\n(Operation cancelled.)")
        code = 130
    print()
    if code == 0:
        print("Completed successfully (exit code 0).")
    else:
        print(f"Finished with errors (exit code {code}).")
    prompt_enter()


def option_preview_module() -> int:
    by_number = discovered_modules()
    if not by_number:
        print("No ClassNotes modules discovered. Check Linefolders ClassNotes/ path.")
        return 1
    print()
    print("Discovered modules (ClassNotes):")
    for line in list_modules_lines(by_number):
        print(line)
    print()
    try:
        raw = input("Enter module number (e.g. 09), or blank to cancel: ").strip()
    except KeyboardInterrupt:
        return 130
    if not raw:
        print("Cancelled.")
        return 0
    num = validate_module_number(raw, by_number)
    if num is None:
        print(f"Invalid module number: {raw!r}")
        return 2
    return run_npm(["sync:content", "--", "--module", str(num)])


def option_publish_content() -> int:
    print()
    print("Reviewed content publication")
    print("-" * 60)
    print("  1. Synchronize all eligible changes")
    print("  2. Synchronize a specific module")
    print("  3. Synchronize a specific lesson")
    print("  4. Synchronize new lessons only")
    print("  0. Cancel")
    print()
    try:
        sub = prompt_choice("Select scope: ", {"0", "1", "2", "3", "4"})
    except KeyboardInterrupt:
        return 130
    if sub == "0":
        print("Cancelled.")
        return 0

    scope: dict = {}
    if sub == "1":
        scope = {"all": True}
    elif sub == "2":
        by_number = discovered_modules()
        if not by_number:
            print("No modules discovered.")
            return 1
        for line in list_modules_lines(by_number):
            print(line)
        raw = input("Enter module number: ").strip()
        num = validate_module_number(raw, by_number)
        if num is None:
            print("Invalid module number.")
            return 2
        scope = {"module": num}
    elif sub == "3":
        entries = load_content_map().trackable_lesson_entries()
        ids = sorted(e.slug for e in entries)
        print(f"{len(ids)} trackable lessons. Enter the full lesson id.")
        print("Example: basic-mathematics/essence-linear-algebra/01-vectors")
        lesson = input("Lesson id: ").strip()
        if lesson not in ids:
            print("Lesson id not found in content map.")
            return 2
        scope = {"lesson": lesson}
    elif sub == "4":
        scope = {"new_only": True}

    if not require_source_available() and sub in {"1", "2", "3", "4"}:
        return 1

    plan = build_sync_plan_for_scope(scope)
    executable, protected, conflicts = summarize_executable(plan)
    if plan.blocking_count:
        print()
        print("BLOCKING: conflicts or invalid references must be resolved before apply.")
        print(f"  blocking operations : {plan.blocking_count}")
        print(f"  conflicts             : {conflicts}")
        return 2
    if executable == 0:
        print()
        print("No executable create/update operations in this scope.")
        print(f"  protected lessons in plan : {protected}")
        print("Protected divergent lessons are not auto-approved.")
        return 0

    plan_path = unique_plan_path("content")
    sync_args = scope_to_sync_argv(scope)
    dry_argv = ["sync:content", "--", *sync_args, "--dry-run", "--save-plan", str(plan_path)]
    code = run_npm(dry_argv)
    if code != 0:
        return code
    print_plan_summary_from_file(plan_path)

    print()
    print("Protected lessons in plan are not modified unless explicitly reconciled.")
    print(f"Plan saved under: {plan_storage_dir()}")
    try:
        inspect = input("Open plan in Notepad? (y/N): ").strip().lower()
    except KeyboardInterrupt:
        return 130
    if inspect == "y":
        subprocess.Popen(["notepad.exe", str(plan_path)], shell=False)

    try:
        confirm = input(
            'Type PUBLISH to apply this plan with production safeguards, or anything else to cancel: '
        ).strip()
    except KeyboardInterrupt:
        return 130
    if confirm != "PUBLISH":
        print("Publication cancelled (plan file kept for review).")
        return 0

    apply_argv = ["sync:content", "--", *sync_args, "--apply", "--approved-plan", str(plan_path)]
    env_patch = {ENV_SYNC_ALLOW: "1"}
    try:
        code = run_npm(apply_argv, extra_env=env_patch)
    finally:
        os.environ.pop(ENV_SYNC_ALLOW, None)

    if code == 0:
        try:
            v = input("Run quick validation now? (Y/n): ").strip().lower()
        except KeyboardInterrupt:
            return code
        if v in ("", "y", "yes"):
            run_npm(["sync:validate", "--", "--quick"])
    return code


def option_catalog_preview_db() -> int:
    print()
    print("Database catalogue preview (read-only planning)")
    print("-" * 60)
    print("This connects to the Supabase project configured in .env and reads catalogue")
    print("metadata to build a dry-run plan. It does not insert, update, archive, or delete.")
    print(f"Target label: {supabase_label_from_env()}")
    prompt_enter("Press Enter to continue or Ctrl+C to cancel...")
    return run_npm(["sync:catalog", "--", "--dry-run"])


def option_catalog_apply() -> int:
    label = supabase_label_from_env()
    print()
    print("Reviewed catalogue publication")
    print("-" * 60)
    print(f"Intended Supabase project: {label}")
    base_url = load_env_file_value("QM_DEPLOYMENT_BASE_URL") or ""
    if not base_url:
        print()
        print("QM_DEPLOYMENT_BASE_URL is not set in the environment or .env file.")
        print("Catalogue apply requires deployment verification evidence.")
        print("Example: set QM_DEPLOYMENT_BASE_URL=https://your-app.onrender.com")
        return 2
    print(f"Deployment base URL: {base_url}")
    try:
        typed = input("Re-type the Supabase project label to confirm (or blank to cancel): ").strip()
    except KeyboardInterrupt:
        return 130
    if not typed:
        print("Cancelled.")
        return 0
    if typed != label:
        print("Label mismatch. Cancelled for safety.")
        return 2

    plan_path = unique_plan_path("catalog")
    dry_argv = [
        "sync:catalog",
        "--",
        "--dry-run",
        "--verify-deployment",
        "--save-plan",
        str(plan_path),
    ]
    code = run_npm(dry_argv)
    if code != 0:
        return code
    if plan_path.is_file():
        doc = json.loads(plan_path.read_text(encoding="utf-8"))
        print()
        print("Catalogue plan summary")
        print(f"  blockingCount   : {doc.get('blockingCount')}")
        print(f"  lessonsToCreate : {doc.get('lessonsToCreate')}")
        print(f"  lessonsToUpdate : {doc.get('lessonsToUpdate')}")
        print(f"  path            : {plan_path}")

    try:
        confirm = input('Type CATALOG-APPLY to publish catalogue changes, or anything else to cancel: ').strip()
    except KeyboardInterrupt:
        return 130
    if confirm != "CATALOG-APPLY":
        print("Cancelled.")
        return 0

    apply_argv = ["sync:catalog", "--", "--apply", "--approved-plan", str(plan_path)]
    env_patch = {ENV_CATALOG_ALLOW: "1"}
    try:
        code = run_npm(apply_argv, extra_env=env_patch)
    finally:
        os.environ.pop(ENV_CATALOG_ALLOW, None)
    return code


def option_init_baseline() -> int:
    from content_sync.sync_state import load_sync_state

    state = load_sync_state()
    print()
    print("Synchronization baseline initialization")
    print("-" * 60)
    if state is not None:
        print("STATUS: A baseline already exists.")
        print("Re-initializing REPLACES synchronization state only (MDX and public assets are untouched).")
        print("Protected divergent lessons are NOT auto-adopted.")
        try:
            ack = input('Type REPLACE to continue, or press Enter to cancel: ').strip()
        except KeyboardInterrupt:
            return 130
        if ack != "REPLACE":
            print("Cancelled.")
            return 0
    else:
        print("STATUS: Baseline is not initialized.")

    ownership = load_lesson_ownership_stats()
    if ownership:
        print()
        print(
            f"Audit reference: {ownership.get('divergent_count', '?')} divergent protected lessons "
            f"of {ownership.get('lesson_count', '?')} tracked (see docs/audit/lesson-ownership.json)."
        )

    code = run_npm(["sync:content", "--", "--init-baseline", "--dry-run"])
    if code != 0:
        return code

    try:
        confirm = input('Type INIT-BASELINE to write synchronization state, or anything else to cancel: ').strip()
    except KeyboardInterrupt:
        return 130
    if confirm != "INIT-BASELINE":
        print("Cancelled.")
        return 0
    return run_npm(["sync:content", "--", "--init-baseline", "--apply"])


def option_dual_dev_watch() -> int:
    dev_running = is_dev_server_listening()
    watch_running = is_content_watch_running()
    if dev_running:
        print("Website dev server already appears to be listening on port 4321.")
    if watch_running:
        print("A content watch process may already be running.")
    if dev_running and watch_running:
        print("Both processes appear active. Open browsers or stop existing windows if needed.")
        return 0
    if not dev_running:
        start_windows_terminal(
            title="Quantum Mechanics Learning — Website",
            inner_commands="npm run dev",
        )
        print("Started website terminal.")
    if not watch_running:
        start_windows_terminal(
            title="Quantum Mechanics Learning — Content Monitor",
            inner_commands="npm run sync:content -- --watch",
        )
        print("Started content monitor terminal (preview-only watch).")
    return 0


def main() -> int:
    issues = check_dependencies()
    if issues:
        clear_screen()
        print("Cannot start Content Sync launcher:")
        for msg in issues:
            print(f"  - {msg}")
        prompt_enter()
        return 127

    while True:
        try:
            clear_screen()
            dash = build_dashboard()
            print(format_dashboard(dash))
            print(MENU, end="")
            choice = input().strip()
        except KeyboardInterrupt:
            print("\nExiting.")
            return 0

        if choice == "0":
            print("Goodbye.")
            return 0
        if choice not in {str(i) for i in range(1, 19)}:
            print("Invalid menu choice.")
            prompt_enter()
            continue

        if choice in {"1", "2", "4", "5", "7", "12", "17"} and not get_source_config().source.exists():
            if choice != "12":
                print()
                print("Note: Linefolders source is unavailable; results may be limited.")

        handlers = {
            "1": lambda: run_npm(["sync:content"]),
            "2": lambda: run_npm(["sync:content", "--", "--watch"]),
            "3": lambda: run_npm(["sync:learning"]),
            "4": option_preview_module,
            "5": lambda: run_npm(["sync:content", "--", "--new-only"]),
            "6": lambda: run_npm(["sync:content", "--", "--conflicts-only"]),
            "7": option_publish_content,
            "8": lambda: run_npm(["sync:validate", "--", "--quick"]),
            "9": lambda: run_npm(["sync:validate"]),
            "10": lambda: run_npm(["dev"]),
            "11": lambda: run_npm(["build"]),
            "12": option_dual_dev_watch,
            "13": lambda: run_npm(["sync:catalog", "--", "--local-only"]),
            "14": option_catalog_preview_db,
            "15": option_catalog_apply,
            "16": lambda: run_npm(["sync:content", "--", "--init-baseline", "--dry-run"]),
            "17": option_init_baseline,
            "18": lambda: run_npm(["sync:content", "--", "--navigation-report"]),
        }
        run_with_pause(handlers[choice])


if __name__ == "__main__":
    raise SystemExit(main())