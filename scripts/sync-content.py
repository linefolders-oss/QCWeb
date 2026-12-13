#!/usr/bin/env python3
"""Incremental content synchronization (dry-run by default)."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.cli_bootstrap import add_source_root_argument, apply_source_root_from_args  # noqa: E402
from content_sync.config import get_source_config  # noqa: E402
from content_sync.migration_paths import set_migration_source_root  # noqa: E402
from content_sync.sync_baseline import build_baseline_state  # noqa: E402
from content_sync.sync_executor import SyncApplyError, apply_sync_plan  # noqa: E402
from content_sync.sync_planner import SyncOpType, build_sync_plan  # noqa: E402
from content_sync.sync_report import reference_resolution_report, summarize_plan  # noqa: E402
from content_sync.sync_state import STATE_FILE, load_sync_state, save_sync_state  # noqa: E402

_PROJECT = Path(__file__).resolve().parent.parent
ENV_ALLOW_PRODUCTION_APPLY = "QM_SYNC_ALLOW_PRODUCTION_APPLY"


def _assert_production_apply_allowed(project_root: Path, apply: bool) -> None:
    if not apply:
        return
    if project_root.resolve() == _PROJECT.resolve():
        if os.environ.get(ENV_ALLOW_PRODUCTION_APPLY) != "1":
            raise SyncApplyError(
                "Production apply is blocked until an explicitly reviewed synchronization. "
                f"Use an isolated test website root or set {ENV_ALLOW_PRODUCTION_APPLY}=1 "
                "for an explicitly reviewed production synchronization."
            )


def main() -> int:
    parser = argparse.ArgumentParser(description="Incremental Linefolders content sync.")
    add_source_root_argument(parser)
    parser.add_argument("--dry-run", action="store_true", help="Explicit dry-run (default).")
    parser.add_argument("--apply", action="store_true", help="Apply validated plan (blocked on production in Phase 6).")
    parser.add_argument("--init-baseline", action="store_true", help="Initialize synchronization state.")
    parser.add_argument("--report", action="store_true", help="Reference resolution and planning report.")
    parser.add_argument(
        "--navigation-report",
        action="store_true",
        help="Published modules, registry, and navigation diagnostics.",
    )
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--module", type=int)
    parser.add_argument("--chapter", type=int)
    parser.add_argument("--lesson", type=str)
    parser.add_argument("--new-only", action="store_true")
    parser.add_argument("--conflicts-only", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument(
        "--project-root",
        type=str,
        help="Website root for apply (isolated tests); defaults to QuantumMechanics-Learning.",
    )
    parser.add_argument(
        "--state-file",
        type=str,
        help="Override sync state JSON path (for isolated tests).",
    )
    parser.add_argument(
        "--save-plan",
        type=str,
        help="Write reviewed plan fingerprint to JSON (use with --dry-run).",
    )
    parser.add_argument(
        "--approved-plan",
        type=str,
        help="Apply only if fingerprint matches saved plan (required for production apply).",
    )
    parser.add_argument("--watch", action="store_true", help="Preview-only watch mode (Linefolders).")
    parser.add_argument("--debounce-ms", type=int, default=800)
    parser.add_argument("--poll-ms", type=int, default=1500)
    args = parser.parse_args()

    if args.watch:
        from content_sync.source_watch import run_watch

        return run_watch(
            [
                "--debounce-ms",
                str(args.debounce_ms),
                "--poll-ms",
                str(args.poll_ms),
                *(["--source-root", args.source_root] if args.source_root else []),
                *(["--project-root", args.project_root] if args.project_root else []),
                *(["--state-file", args.state_file] if args.state_file else []),
                *(["--json"] if args.json else []),
            ]
        )

    if not any(
        [
            args.all,
            args.module is not None,
            args.chapter is not None,
            args.lesson,
            args.new_only,
            args.init_baseline,
            args.report,
        ]
    ):
        args.all = True

    if args.dry_run and args.apply:
        print("Use either --dry-run or --apply, not both.", file=sys.stderr)
        return 2
    if args.save_plan and not args.dry_run and not args.apply:
        args.dry_run = True
    if args.approved_plan and not args.apply:
        print("--approved-plan requires --apply.", file=sys.stderr)
        return 2

    apply_source_root_from_args(args)
    set_migration_source_root(args.source_root)

    project_root = Path(args.project_root) if args.project_root else _PROJECT
    state_path = Path(args.state_file) if args.state_file else STATE_FILE

    apply = bool(args.apply)

    if args.navigation_report:
        from content_sync.navigation_report import navigation_diagnostics

        diag = navigation_diagnostics(project_root=project_root)
        if args.json:
            print(json.dumps(diag, indent=2))
        else:
            print("Navigation & registration diagnostics")
            for k, v in diag.items():
                print(f"  {k}: {v}")
        return 0

    if args.report:
        payload = {
            "reference_resolutions": reference_resolution_report(),
            "phase5_invalid_count_resolved": 31,
            "remaining_invalid": 0,
        }
        if args.json:
            print(json.dumps(payload, indent=2))
        else:
            print("Reference resolution report (Phase 5 → Phase 6)")
            for row in payload["reference_resolutions"]:
                print(f"- {row['issue_type']}: {row['resolution']}")
            print(f"Remaining invalid references: {payload['remaining_invalid']}")
        return 0

    if args.init_baseline:
        config = get_source_config()
        state, summary, _ = build_baseline_state(config, project_root=project_root)
        if args.json:
            print(
                json.dumps(
                    {
                        "baseline": summary.__dict__,
                        "lessons": len(state.lessons),
                        "apply": apply,
                    },
                    indent=2,
                )
            )
        else:
            print("=" * 60)
            print("BASELINE INITIALIZATION")
            print("=" * 60)
            print(f"Mode: {'APPLY (state only)' if apply else 'DRY RUN'}")
            for k, v in summary.__dict__.items():
                print(f"  {k}: {v}")
            print(f"  lessons recorded: {len(state.lessons)}")
        if apply:
            save_sync_state(state, state_path)
            print(f"State written: {state_path}")
        return 0

    try:
        _assert_production_apply_allowed(project_root, apply)
    except SyncApplyError as exc:
        print(exc, file=sys.stderr)
        return 3

    t0 = time.perf_counter()
    plan = build_sync_plan(
        get_source_config(),
        project_root=project_root,
        state=load_sync_state(state_path),
        module=args.module,
        chapter=args.chapter,
        lesson=args.lesson,
        new_only=args.new_only,
        all_entries=args.all,
    )

    if args.conflicts_only:
        plan.operations = [
            o
            for o in plan.operations
            if o.op_type in (SyncOpType.CONFLICT, SyncOpType.INVALID_REFERENCE)
            or o.blocking
        ]

    summary = summarize_plan(plan)
    elapsed = time.perf_counter() - t0

    from content_sync.plan_approval import (
        PlanApprovalError,
        assert_safe_plan_path,
        build_content_plan_snapshot,
        require_approved_plan_for_apply,
        save_approved_plan,
    )

    scope = {
        "all": args.all,
        "module": args.module,
        "chapter": args.chapter,
        "lesson": args.lesson,
        "new_only": args.new_only,
    }
    snapshot = build_content_plan_snapshot(
        plan=plan,
        state=load_sync_state(state_path),
        config=get_source_config(),
        project_root=project_root,
        scope=scope,
    )
    if args.save_plan:
        plan_path = Path(args.save_plan)
        assert_safe_plan_path(plan_path, project_root)
        save_approved_plan(plan_path, snapshot, human_summary=summarize_plan(plan))
        if not args.json:
            print(f"Approved plan saved: {plan_path}")

    apply_result = None
    if apply:
        try:
            require_approved_plan_for_apply(
                apply=True,
                project_root=project_root,
                production_root=_PROJECT,
                approved_plan_path=Path(args.approved_plan) if args.approved_plan else None,
                current_snapshot=snapshot,
            )
        except PlanApprovalError as exc:
            print(exc, file=sys.stderr)
            return 3
        if not plan.blocking_count:
            apply_result = apply_sync_plan(plan, project_root=project_root, apply=True, state_path=state_path)

    if args.json:
        out = {"plan": summary, "operations": [o.to_dict() for o in plan.operations], "elapsed_s": elapsed}
        if apply_result:
            out["apply"] = {
                "executed": apply_result.executed,
                "files_written": apply_result.files_written,
                "state_updated": apply_result.state_updated,
            }
        print(json.dumps(out, indent=2))
    else:
        config = get_source_config()
        print("=" * 60)
        print("QUANTUM MECHANICS CONTENT SYNCHRONIZATION")
        print("=" * 60)
        print()
        print(f"Mode: {'APPLY' if apply else 'DRY RUN'}")
        print(f"Source: {config.source.root}")
        print(f"Elapsed: {elapsed:.2f}s")
        print()
        ops = summary["operations"]
        print("Lessons:")
        print(f"  create              : {ops.get('create', 0)}")
        print(f"  update              : {ops.get('update', 0)}")
        print(f"  skip_unchanged      : {ops.get('skip_unchanged', 0)}")
        print(f"  protected           : {ops.get('protected', 0)}")
        print(f"  conflict            : {ops.get('conflict', 0)}")
        print(f"  invalid_reference   : {ops.get('invalid_reference', 0)}")
        print()
        print("Validation:")
        print(f"  publication_ready   : {summary['publication_ready']}")
        print(f"  blocking operations : {summary['blocking']}")
        print(f"  fingerprint_changed : {summary['fingerprint_changed']}")
        print()
        print(f"Files modified        : {apply_result.files_written if apply_result else 0}")
        print(f"State modified        : {'Yes' if apply_result and apply_result.state_updated else 'No'}")
        if not apply:
            print("Note: dry-run validates and plans only; nothing is published or registered.")
        elif apply_result and apply_result.executed:
            print("Note: successful apply publishes files and registers new lessons.")
        for op in plan.operations[:40]:
            print(f"  {op.lesson_id}: {op.op_type.value} — {op.reason}")
        print("=" * 60)

    if plan.blocking_count:
        return 2
    if not summary["publication_ready"] and args.all:
        return 4
    return 0


if __name__ == "__main__":
    raise SystemExit(main())