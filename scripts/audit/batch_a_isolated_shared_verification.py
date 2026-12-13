#!/usr/bin/env python3
"""Isolated Batch A adopt with explicit asset resolutions — no manual pre-align."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[1]
_ROOT = _SCRIPTS.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.config import ENV_SOURCE_ROOT, get_source_config
from content_sync.paths import ENV_REGISTRY_PATH, ENV_SYNC_RESOLUTIONS_PATH, ENV_SYNC_STATE_PATH
from content_sync.plan_approval import build_content_plan_snapshot, fingerprint_snapshot, save_approved_plan
from content_sync.sync_baseline import CLASS_SOURCE_MANAGED
from content_sync.sync_executor import apply_sync_plan
from content_sync.sync_planner import build_sync_plan
from content_sync.sync_state import load_sync_state
from content_sync.tests.production_inventory import capture_production_inventory, diff_inventories

import importlib.util

_prep = _SCRIPTS / "audit" / "batch_a_adoption_prep.py"
_spec = importlib.util.spec_from_file_location("batch_a_adoption_prep", _prep)
_mod = importlib.util.module_from_spec(_spec)
assert _spec.loader
_spec.loader.exec_module(_mod)
_copy_site_skeleton = _mod._copy_site_skeleton
_run_with_env = _mod._run_with_env
_LF_ROOT = _mod._LF_ROOT
_PROD_STATE = _mod._PROD_STATE
_PROD_REG = _mod._PROD_REG
_PROD_RES = _mod._PROD_RES

_AUDIT = _ROOT / "docs" / "audit"


def setup_site(lesson_ids: list[str]) -> tuple[Path, dict]:
    tmp = Path(tempfile.mkdtemp(prefix="qm-batch-a-shared-"))
    site = tmp / "site"
    _copy_site_skeleton(site, lesson_ids)
    nm = site / "node_modules"
    state_path = tmp / "sync_state.json"
    reg_path = tmp / "registry.json"
    res_path = tmp / "sync_resolutions.json"
    journal = tmp / "journal.json"
    journal.write_text("[]\n", encoding="utf-8")
    shutil.copy2(_PROD_STATE, state_path)
    shutil.copy2(_PROD_REG, reg_path)
    merged = json.loads((_PROD_RES).read_text(encoding="utf-8"))
    merged.setdefault("resolutions", []).extend(
        json.loads((_AUDIT / "proposed-batch-a-adoption-resolutions.json").read_text())["resolutions"]
    )
    merged["resolutions"].extend(
        json.loads((_AUDIT / "proposed-batch-a-asset-resolutions.json").read_text())["resolutions"]
    )
    res_path.write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")
    env = {
        ENV_SOURCE_ROOT: str(_LF_ROOT),
        ENV_SYNC_STATE_PATH: str(state_path),
        ENV_REGISTRY_PATH: str(reg_path),
        ENV_SYNC_RESOLUTIONS_PATH: str(res_path),
        "QM_SYNC_JOURNAL_PATH": str(journal),
    }
    return tmp, {"site": site, "state_path": state_path, "registry_path": reg_path, "env": env, "lesson_ids": lesson_ids}


def main() -> int:
    before = capture_production_inventory()
    lesson_ids = [
        r["lesson_id"] for r in json.loads((_AUDIT / "proposed-batch-a-adoption-resolutions.json").read_text())["resolutions"]
    ]
    tmp, ctx = setup_site(lesson_ids)
    site = ctx["site"]
    results: dict = {}

    def _run():
        cfg = get_source_config()
        state = load_sync_state(ctx["state_path"])
        plan = build_sync_plan(cfg, project_root=site, state=state, all_entries=True)
        results["publication_ready"] = plan.validation_publication_ready
        results["blocking"] = plan.blocking_count
        snap = build_content_plan_snapshot(
            plan=plan, state=state, config=cfg, project_root=site, scope={"batch": "A-shared"}
        )
        plan_path = tmp / "isolated-plan.json"
        save_approved_plan(plan_path, snap)
        results["fingerprint"] = fingerprint_snapshot(snap)
        r1 = apply_sync_plan(plan, project_root=site, apply=True, state_path=ctx["state_path"], registry_path=ctx["registry_path"])
        results["first_apply"] = len(r1.executed)
        state2 = load_sync_state(ctx["state_path"])
        plan2 = build_sync_plan(cfg, project_root=site, state=state2, all_entries=True)
        results["second_plan_blocking"] = plan2.blocking_count
        results["second_plan_publication_ready"] = plan2.validation_publication_ready
        if plan2.blocking_count:
            results["second_apply"] = 0
        else:
            r2 = apply_sync_plan(
                plan2, project_root=site, apply=True, state_path=ctx["state_path"], registry_path=ctx["registry_path"]
            )
            results["second_apply"] = len(r2.executed)
        results["source_managed"] = sum(
            1 for lid in lesson_ids if state2.lessons.get(lid) and state2.lessons[lid].classification == CLASS_SOURCE_MANAGED
        )
        return results

    try:
        results.update(_run_with_env(ctx["env"], _run))
    except Exception as exc:
        if not results.get("first_apply"):
            results["error"] = str(exc)
        else:
            results["second_apply_error"] = str(exc)

    npm = "npm.cmd" if os.name == "nt" else "npm"
    nm_dir = site / "node_modules"
    try:
        need_ci = not nm_dir.is_dir()
    except PermissionError:
        shutil.rmtree(nm_dir, ignore_errors=True)
        need_ci = True
    if need_ci:
        ci = subprocess.run([npm, "ci", "--ignore-scripts"], cwd=site, capture_output=True, text=True, timeout=900)
        results["npm_ci_exit"] = ci.returncode
        if ci.returncode != 0:
            results["npm_ci_stderr"] = (ci.stderr or "")[-1500:]
    build = subprocess.run(
        [npm, "run", "build"],
        cwd=site,
        env={**os.environ, **ctx["env"]},
        capture_output=True,
        text=True,
        timeout=900,
    )
    results["build_exit"] = build.returncode
    results["build_dist"] = (site / "dist").is_dir()
    if build.returncode != 0:
        results["build_stderr_tail"] = (build.stderr or "")[-2000:]

    shutil.copy2(tmp / "isolated-plan.json", _AUDIT / "batch-a-isolated-shared-plan.json")
    (_AUDIT / "batch-a-isolated-shared-verification.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    shutil.rmtree(tmp, ignore_errors=True)
    drift = diff_inventories(before, capture_production_inventory())
    print(json.dumps(results, indent=2))
    if drift:
        print("DRIFT", drift, file=sys.stderr)
        return 3
    return 0 if results.get("source_managed") == 26 and results.get("second_apply") == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())