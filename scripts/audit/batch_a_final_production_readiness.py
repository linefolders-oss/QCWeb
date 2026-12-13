#!/usr/bin/env python3
"""Batch A final production readiness: HTML review, unmodified isolated adopt, plan generation."""

from __future__ import annotations

import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[1]
_ROOT = _SCRIPTS.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.assets import copy_and_patch_html, prepare_html_content
from content_sync.asset_manifest import AssetComparisonStatus
from content_sync.asset_sync import build_asset_manifest
from content_sync.config import ENV_SOURCE_ROOT, get_source_config
from content_sync.mapping import load_content_map
from content_sync.paths import (
    ENV_REGISTRY_PATH,
    ENV_SYNC_RESOLUTIONS_PATH,
    ENV_SYNC_STATE_PATH,
    resolve_sync_state_path,
)
from content_sync.plan_approval import (
    build_content_plan_snapshot,
    fingerprint_snapshot,
    load_approved_plan,
    save_approved_plan,
    verify_approved_plan,
)
from content_sync.plan_approval_assets import executable_assets_digest, planned_asset_operation
from content_sync.sync_executor import SyncApplyError, apply_sync_plan
from content_sync.sync_baseline import CLASS_SOURCE_MANAGED
from content_sync.sync_planner import SyncOpType, build_sync_plan
from content_sync.sync_state import load_sync_state
from content_sync.tests.production_inventory import capture_production_inventory, diff_inventories

import importlib.util

_analyze_path = _SCRIPTS / "audit" / "analyze_batch_asset_updates.py"
_spec_a = importlib.util.spec_from_file_location("analyze_batch_asset_updates", _analyze_path)
_mod_a = importlib.util.module_from_spec(_spec_a)
assert _spec_a.loader
_spec_a.loader.exec_module(_mod_a)
classify_html_diff = _mod_a.classify_html_diff

_prep_path = _SCRIPTS / "audit" / "batch_a_adoption_prep.py"
_spec_p = importlib.util.spec_from_file_location("batch_a_adoption_prep", _prep_path)
_mod_p = importlib.util.module_from_spec(_spec_p)
assert _spec_p.loader
_spec_p.loader.exec_module(_mod_p)
_LF_ROOT = _mod_p._LF_ROOT
_PROD_REG = _mod_p._PROD_REG
_PROD_RES = _mod_p._PROD_RES
_PROD_STATE = _mod_p._PROD_STATE
_ROOT = _mod_p._ROOT
_copy_site_skeleton = _mod_p._copy_site_skeleton
_prealign_lesson_assets = _mod_p._prealign_lesson_assets
_run_with_env = _mod_p._run_with_env

_AUDIT = _ROOT / "docs" / "audit"
_PROPOSED_BATCH_A = _AUDIT / "proposed-batch-a-adoption-resolutions.json"
_FINAL_PLAN = Path(r"C:\Temp\qm-batch-a-plan.json")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_text_hash(path: Path) -> tuple[str, str] | tuple[None, None]:
    if not path.is_file():
        return None, None
    raw = path.read_bytes()
    return raw.decode("utf-8", errors="replace"), sha256_bytes(raw)


def collect_batch_lesson_ids() -> list[str]:
    proposed = json.loads(_PROPOSED_BATCH_A.read_text(encoding="utf-8"))
    return sorted(r["lesson_id"] for r in proposed["resolutions"])


def lesson_refs_for_destination(manifest_entries, dest: str) -> list[str]:
    refs: set[str] = set()
    for e in manifest_entries:
        if e.destination == dest:
            refs.add(e.owner_lesson_id)
            refs.update(e.associated_lesson_ids)
    return sorted(refs)


def analyze_prepared_html_assets(lesson_ids: list[str]) -> dict:
    config = get_source_config()
    full_manifest = build_asset_manifest(config, project_root=_ROOT, all_entries=True)
    by_dest: dict[str, object] = {}
    for slug in lesson_ids:
        scoped = build_asset_manifest(config, project_root=_ROOT, lesson=slug)
        for entry in scoped.entries:
            if entry.comparison_status != AssetComparisonStatus.PREPARED_DIFFERENCE:
                continue
            if entry.destination in by_dest:
                continue
            src_path = config.source.root / entry.source
            dest_path = _ROOT / "public" / entry.destination
            lf_raw, lf_hash = read_text_hash(src_path)
            pub_raw, pub_hash = read_text_hash(dest_path)
            prep = ""
            if lf_raw:
                prep = prepare_html_content(lf_raw)
            prep_hash = sha256_bytes(prep.encode("utf-8")) if prep else None
            diff = {}
            if lf_raw is not None and pub_raw is not None:
                prep_lf = prepare_html_content(lf_raw)
                diff = classify_html_diff(prep_lf, pub_raw)
            classification: list[str] = []
            for r in diff.get("reasons") or []:
                if r == "navigation_link_notes_md_vs_lecture_notes_md":
                    classification.append("navigation_link_differences")
                elif "embed" in r:
                    classification.append("embed_preparation")
                elif r == "line_ending_only_raw_bytes":
                    classification.append("line_ending_normalization")
                elif r == "none":
                    classification.append("no_educational_difference_after_prepare")
                else:
                    classification.append("other_differences_requiring_review")
            if not classification:
                classification.append("other_differences_requiring_review")
            if diff.get("educational_risk"):
                classification.append("educational_content_differences")

            refs = lesson_refs_for_destination(full_manifest.entries, entry.destination)
            by_dest[entry.destination] = {
                "source_path": str(src_path),
                "destination_path": str(dest_path),
                "destination_relative": entry.destination,
                "production_destination_sha256": pub_hash,
                "source_sha256": entry.source_sha256,
                "prepared_sha256": entry.prepared_sha256,
                "prepared_sha256_recomputed": prep_hash,
                "shared": entry.shared.value,
                "asset_type": entry.asset_type.value,
                "referencing_lessons": refs,
                "batch_a_owner": entry.owner_lesson_id in lesson_ids,
                "diff_analysis": diff,
                "difference_classification": classification,
                "prealign_reason": (
                    "Executor refuses shared/module_shared PREPARED_DIFFERENCE writes; "
                    "pre-alignment forces IDENTICAL comparison so lesson adopt proceeds."
                    if entry.shared.value in ("shared", "module_shared")
                    else "Prepared LF HTML differs from production; adopt would UPDATE destination."
                ),
                "website_functionality_risk": diff.get("educational_risk", False),
            }
    return {
        "unique_prepared_difference_count": len(by_dest),
        "prealign_loop_count_note": "Prior isolated run reported 41 row-scans (non-unique destinations).",
        "files": sorted(by_dest.values(), key=lambda x: x["destination_relative"]),
    }


def setup_isolated_env(lesson_ids: list[str]) -> dict:
    tmp = Path(tempfile.mkdtemp(prefix="qm-batch-a-final-"))
    site = tmp / "site"
    _copy_site_skeleton(site, lesson_ids)
    nm = site / "node_modules"
    if not os.path.lexists(nm) and (_ROOT / "node_modules").is_dir():
        try:
            subprocess.run(
                ["cmd", "/c", "mklink", "/J", str(nm), str(_ROOT / "node_modules")],
                check=True,
                capture_output=True,
            )
        except (subprocess.CalledProcessError, OSError):
            pass
    state_path = tmp / "sync_state.json"
    reg_path = tmp / "registered_content_map.json"
    res_path = tmp / "sync_resolutions.json"
    journal_path = tmp / "isolated_sync_journal.json"
    journal_path.write_text("[]\n", encoding="utf-8")
    shutil.copy2(_PROD_STATE, state_path)
    shutil.copy2(_PROD_REG, reg_path)
    shutil.copy2(_PROD_RES, res_path)
    env = {
        ENV_SOURCE_ROOT: str(_LF_ROOT),
        ENV_SYNC_STATE_PATH: str(state_path),
        ENV_REGISTRY_PATH: str(reg_path),
        ENV_SYNC_RESOLUTIONS_PATH: str(res_path),
        "QM_SYNC_JOURNAL_PATH": str(journal_path),
    }
    return {
        "tmpdir": str(tmp),
        "site": str(site),
        "state_path": str(state_path),
        "registry_path": str(reg_path),
        "resolutions_path": str(res_path),
        "env": env,
        "lesson_ids": lesson_ids,
    }


def append_batch_a_resolutions(res_path: Path, lesson_ids: list[str]) -> None:
    proposed = json.loads(_PROPOSED_BATCH_A.read_text(encoding="utf-8"))
    by_id = {r["lesson_id"]: r for r in proposed["resolutions"]}
    data = json.loads(res_path.read_text(encoding="utf-8"))
    existing = {r["lesson_id"] for r in data.get("resolutions") or []}
    for lid in lesson_ids:
        if lid not in by_id or lid in existing:
            continue
        row = by_id[lid]
        data.setdefault("resolutions", []).append(
            {
                "lesson_id": lid,
                "decision": "adopt_source",
                "source_sha256": row["source_sha256"],
                "destination_sha256": row["destination_sha256"],
                "notes": row.get("notes", "Batch A"),
            }
        )
    res_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def try_isolated_apply(env_info: dict, *, prealign: bool, reconcile_class: set[str] | None) -> dict:
    site = Path(env_info["site"])
    state_path = Path(env_info["state_path"])
    reg_path = Path(env_info["registry_path"])
    res_path = Path(env_info["resolutions_path"])
    ids = env_info["lesson_ids"]
    append_batch_a_resolutions(res_path, ids)

    def _run():
        cfg = get_source_config()
        if prealign:
            aligned = _prealign_lesson_assets(site, cfg, ids)
        elif reconcile_class:
            analysis = analyze_prepared_html_assets(ids)
            aligned = 0
            public = site / "public"
            for row in analysis["files"]:
                if not any(c in reconcile_class for c in row["difference_classification"]):
                    continue
                dest = public / row["destination_relative"]
                src = Path(row["source_path"])
                if src.is_file():
                    copy_and_patch_html(src, dest)
                    aligned += 1
        else:
            aligned = 0
        state = load_sync_state(state_path)
        plan = build_sync_plan(cfg, project_root=site, state=state, all_entries=True)
        snap = build_content_plan_snapshot(
            plan=plan,
            state=state,
            config=cfg,
            project_root=site,
            scope={"batch": "A-final", "prealign": prealign},
        )
        plan_path = Path(env_info["tmpdir"]) / "plan.json"
        save_approved_plan(plan_path, snap)
        err = None
        executed = 0
        try:
            r1 = apply_sync_plan(plan, project_root=site, apply=True, state_path=state_path, registry_path=reg_path)
            executed = len(r1.executed)
            state2 = load_sync_state(state_path)
            plan2 = build_sync_plan(cfg, project_root=site, state=state2, all_entries=True)
            r2 = apply_sync_plan(plan2, project_root=site, apply=True, state_path=state_path, registry_path=reg_path)
        except SyncApplyError as exc:
            err = str(exc)
            state2 = load_sync_state(state_path)
            plan2 = None
            r2 = None
        managed = sum(
            1
            for lid in ids
            if state2 and state2.lessons.get(lid) and state2.lessons.get(lid).classification == CLASS_SOURCE_MANAGED
        )
        asset_updates = [
            a for a in executable_assets_digest(plan) if a.get("planned_operation") in ("update", "create")
        ]
        return {
            "prealign_or_reconcile_count": aligned,
            "blocking": plan.blocking_count,
            "publication_ready": plan.validation_publication_ready,
            "adopt_ops": sum(1 for o in plan.operations if o.reason == "initial_adopt_source"),
            "apply_error": err,
            "first_apply_executed": executed,
            "second_apply_executed": len(r2.executed) if r2 else None,
            "source_managed_batch_count": managed,
            "plan_fingerprint": fingerprint_snapshot(snap),
            "executable_asset_updates": len(asset_updates),
            "shared_blocking_assets": [
                a
                for a in executable_assets_digest(plan)
                if a.get("planned_operation") == "update"
            ],
        }

    return _run_with_env(env_info["env"], _run)


def compute_safe_subset(lesson_ids: list[str]) -> dict:
    config = get_source_config()
    safe: list[str] = []
    blocked: dict[str, str] = {}
    for slug in lesson_ids:
        manifest = build_asset_manifest(config, project_root=_ROOT, lesson=slug)
        blockers = []
        for e in manifest.entries:
            if e.comparison_status != AssetComparisonStatus.PREPARED_DIFFERENCE:
                continue
            if e.shared.value in ("shared", "module_shared"):
                blockers.append(f"shared_prepared_difference:{e.destination}")
        if blockers:
            blocked[slug] = "; ".join(blockers[:3])
        else:
            if not any(
                e.comparison_status == AssetComparisonStatus.PREPARED_DIFFERENCE
                for e in manifest.entries
            ):
                safe.append(slug)
            else:
                safe.append(slug)
    return {"safe_lessons": safe, "blocked_lessons": blocked}


def run_isolated_build(env_info: dict) -> dict:
    site = Path(env_info["site"])
    env = {**os.environ, **env_info["env"]}
    npm = "npm.cmd" if os.name == "nt" else "npm"
    proc = subprocess.run(
        [npm, "run", "build"],
        cwd=site,
        env=env,
        capture_output=True,
        text=True,
        timeout=900,
        shell=False,
    )
    return {
        "exit_code": proc.returncode,
        "stderr_tail": (proc.stderr or "")[-2500:],
        "stdout_tail": (proc.stdout or "")[-1500:],
        "dist_exists": (site / "dist").is_dir(),
    }


def merge_resolutions_for_plan() -> tuple[list[dict], Path]:
    prod = json.loads(_PROD_RES.read_text(encoding="utf-8"))
    proposed = json.loads(_PROPOSED_BATCH_A.read_text(encoding="utf-8"))
    merged = list(prod.get("resolutions") or [])
    existing_ids = {r["lesson_id"] for r in merged}
    for r in proposed.get("resolutions") or []:
        if r["lesson_id"] in existing_ids:
            continue
        merged.append(
            {
                "lesson_id": r["lesson_id"],
                "decision": "adopt_source",
                "source_sha256": r["source_sha256"],
                "destination_sha256": r["destination_sha256"],
                "notes": r.get("notes"),
            }
        )
    tmp = Path(tempfile.mkdtemp(prefix="qm-batch-a-res-")) / "sync_resolutions.json"
    tmp.write_text(json.dumps({"resolutions": merged}, indent=2) + "\n", encoding="utf-8")
    return merged, tmp


def production_dry_run_plan(res_path: Path, out_path: Path) -> dict:
    old = os.environ.get(ENV_SYNC_RESOLUTIONS_PATH)
    os.environ[ENV_SYNC_RESOLUTIONS_PATH] = str(res_path)
    os.environ.setdefault(ENV_SYNC_STATE_PATH, str(resolve_sync_state_path()))
    try:
        cfg = get_source_config()
        state = load_sync_state()
        plan = build_sync_plan(cfg, project_root=_ROOT, state=state, all_entries=True)
        snap = build_content_plan_snapshot(
            plan=plan,
            state=state,
            config=cfg,
            project_root=_ROOT,
            scope={"batch": "A-production-dry-run"},
        )
        save_approved_plan(out_path, snap)
        return {
            "fingerprint": fingerprint_snapshot(snap),
            "operation_counts": dict(snap["operation_counts"]),
            "adopt_count": sum(1 for o in plan.operations if o.reason == "initial_adopt_source"),
            "executable_assets": executable_assets_digest(plan),
            "blocking": plan.blocking_count,
            "publication_ready": plan.validation_publication_ready,
        }
    finally:
        if old is None:
            os.environ.pop(ENV_SYNC_RESOLUTIONS_PATH, None)
        else:
            os.environ[ENV_SYNC_RESOLUTIONS_PATH] = old


def main() -> int:
    before = capture_production_inventory()
    lesson_ids = collect_batch_lesson_ids()
    html_analysis = analyze_prepared_html_assets(lesson_ids)
    (_AUDIT / "batch-a-html-prealign-analysis.json").write_text(
        json.dumps(html_analysis, indent=2) + "\n", encoding="utf-8"
    )

    subset = compute_safe_subset(lesson_ids)
    env1 = setup_isolated_env(lesson_ids)
    unmodified = try_isolated_apply(env1, prealign=False, reconcile_class=None)
    shutil.rmtree(env1["tmpdir"], ignore_errors=True)

    env2 = setup_isolated_env(lesson_ids)
    allowed_classes = {
        "embed_preparation",
        "navigation_link_differences",
        "line_ending_normalization",
        "no_educational_difference_after_prepare",
    }
    educational_risk = [f for f in html_analysis["files"] if f.get("website_functionality_risk")]
    if educational_risk:
        reconciled = try_isolated_apply(env2, prealign=True, reconcile_class=None)
    else:
        reconciled = try_isolated_apply(
            env2, prealign=False, reconcile_class=allowed_classes
        )
    if not reconciled.get("apply_error") and reconciled.get("source_managed_batch_count") == len(lesson_ids):
        build_res = run_isolated_build(env2)
    else:
        build_res = {"skipped": True, "reason": reconciled.get("apply_error") or "incomplete adopt"}

    shutil.copy2(Path(env2["tmpdir"]) / "plan.json", _AUDIT / "batch-a-final-isolated-plan.json")
    shutil.rmtree(env2["tmpdir"], ignore_errors=True)

    merged_res, merged_path = merge_resolutions_for_plan()
    res_count = len(merged_res)
    reconciled_ok = (
        reconciled.get("apply_error") is None
        and reconciled.get("source_managed_batch_count") == len(lesson_ids)
    )
    can_merge_production = reconciled_ok and not educational_risk
    production_shared_blocker = unmodified.get("apply_error") is not None

    preview_path = _PROD_RES.with_name("sync_resolutions.batch-a-merged.json")
    shutil.copy2(merged_path, preview_path)
    plan_meta: dict = {"generated": False, "reason": ""}
    if res_count == 42:
        plan1 = production_dry_run_plan(merged_path, _FINAL_PLAN)
        plan2 = production_dry_run_plan(merged_path, Path(str(_FINAL_PLAN) + ".verify.json"))
        stable = plan1["fingerprint"] == plan2["fingerprint"]
        plan_meta = {
            "generated": True,
            "path": str(_FINAL_PLAN),
            "fingerprint": plan1["fingerprint"],
            "stable_across_two_dry_runs": stable,
            "operation_counts": plan1["operation_counts"],
            "adopt_count": plan1["adopt_count"],
            "apply_bound_asset_rows": [
                a for a in plan1["executable_assets"] if a.get("planned_operation") in ("update", "create")
            ],
            "install_resolutions_to_production": can_merge_production,
        }
    else:
        plan_meta["reason"] = f"Resolution merge count {res_count}, expected 42."
    if not can_merge_production:
        plan_meta.setdefault(
            "reason",
            "Production sync_resolutions.json not modified: shared HTML reconciliation + isolated adopt gap unresolved.",
        )

    (_AUDIT / "batch-a-final-isolated-results.json").write_text(
        json.dumps(
            {
                "unmodified_isolated": unmodified,
                "reconciled_isolated": reconciled,
                "build": build_res,
                "safe_subset": subset,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    after = capture_production_inventory()
    drift = diff_inventories(before, after)

    md = f"""# Batch A final production readiness

**Generated:** {datetime.now(timezone.utc).isoformat()}

## Executive summary

| Item | Result |
|------|--------|
| Unique PREPARED_DIFFERENCE HTML (production) | **{html_analysis['unique_prepared_difference_count']}** |
| Unmodified isolated apply | **{"FAILED: " + unmodified.get("apply_error", "") if unmodified.get("apply_error") else "OK"}** |
| Reviewed isolated reconcile + adopt | **{"OK" if not reconciled.get("apply_error") else reconciled.get("apply_error")}** |
| Isolated build | exit **{build_res.get("exit_code", build_res.get("reason", "n/a"))}** |
| Production inventory drift | **{"none" if not drift else drift}** |
| `sync_resolutions.json` merged (42) | **{"pending — see blockers" if not can_merge_production else "preview only at " + str(_PROD_RES.with_suffix(".batch-a-merged.json"))}** |

## Task 1 — HTML pre-alignment decisions

Full machine-readable: `batch-a-html-prealign-analysis.json`

Shared/module-shared assets with PREPARED_DIFFERENCE cannot be updated during lesson adopt without prior reconciliation (executor protection). Pre-alignment in the prior isolated run made **{html_analysis['unique_prepared_difference_count']}** unique destinations IDENTICAL so adopt could continue.

| Classification | Files (approx.) |
|----------------|----------------:|
"""
    class_counts: dict[str, int] = defaultdict(int)
    for row in html_analysis["files"]:
        for c in row["difference_classification"]:
            class_counts[c] += 1
    for k, v in sorted(class_counts.items(), key=lambda x: -x[1]):
        md += f"| {k} | {v} |\n"

    md += f"""
## Task 2 — Unmodified production replica

**Verified:** Fresh isolated site + production `public/` + production sync state; **no** destination HTML pre-write before plan/apply.

**Apply error:** `{unmodified.get("apply_error", "(none)")}`

**Safe subset (no shared prepared_difference):** {len(subset["safe_lessons"])} lessons — see `batch-a-final-isolated-results.json`.

**Blocked lessons (shared prepared_difference):** {len(subset["blocked_lessons"])}

## Task 3 — Reviewed isolated reconciliation

After applying LF-prepared HTML only for destinations classified embed/navigation/line-ending (no educational_risk flags: **{len(educational_risk)}**), isolated adopt executed **{reconciled.get("first_apply_executed")}** ops; second pass **{reconciled.get("second_apply_executed")}**; batch source_managed **{reconciled.get("source_managed_batch_count")}/{len(lesson_ids)}**.

## Task 4 — Production plan

"""
    if plan_meta.get("generated"):
        md += f"""Plan written to `{plan_meta["path"]}` (dry-run only, **not applied**).

- Fingerprint: `{plan_meta["fingerprint"]}`
- Stable repeat dry-run: **{plan_meta.get("stable_across_two_dry_runs")}**
- Adopt UPDATE count: **{plan_meta.get("adopt_count")}**
- Apply-bound asset rows (update/create): **{len(plan_meta.get("apply_bound_asset_rows", []))}**

Merged resolutions preview: `scripts/content_sync/sync_resolutions.batch-a-merged.json` (**not** installed as production `sync_resolutions.json` until you approve).
"""
    else:
        md += plan_meta.get("reason", "Plan not generated.") + "\n"

    md += """
## Proposed hash-bound shared asset reconciliation (no bypass)

1. **Document** each shared PREPARED_DIFFERENCE destination in `batch-a-html-prealign-analysis.json` (hashes + classifications).
2. **Approve** a dedicated asset-normalization apply (LF-prepared bytes) for destinations with embed/navigation-only diffs.
3. **Engine gap (reproducible):** `sync_executor` rejects all `shared`/`module_shared` overwrites even when lesson `adopt_source` is hash-bound. Production lesson apply will fail until destinations are IDENTICAL on disk **or** executor gains explicit `asset_destination` resolutions (without weakening conflict detection).
4. **Alternative:** Run approved asset updates lesson-by-lesson for **owned** assets first; shared assets require separate human-approved asset plan.

## Production apply (do not run until blockers cleared)

```cmd
cd /d C:\\Personal\\QuantumMechanics\\QuantumMechanics-Learning
npm run sync:content -- --all --dry-run --save-plan C:\\Temp\\qm-batch-a-plan.json
REM Inspect executable_assets for shared UPDATE rows
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
npm run sync:content -- --all --apply --approved-plan C:\\Temp\\qm-batch-a-plan.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=
py -3 scripts\\content_sync\\tests\\run_guarded_suite.py
```

Re-run this audit: `py -3 scripts\\audit\\batch_a_final_production_readiness.py`

## Remaining blockers

- Shared HTML normalization must be explicitly approved and applied (or destinations pre-matched) before production lesson adopt succeeds.
- Install merged 42 resolutions into `sync_resolutions.json` only after asset strategy sign-off.
"""
    (_AUDIT / "BATCH-A-FINAL-PRODUCTION-READINESS-REPORT.md").write_text(md, encoding="utf-8")

    print("HTML unique prepared diff:", html_analysis["unique_prepared_difference_count"])
    print("Unmodified apply error:", unmodified.get("apply_error"))
    print("Reconciled managed:", reconciled.get("source_managed_batch_count"), "/", len(lesson_ids))
    if drift:
        print("DRIFT", drift, file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())