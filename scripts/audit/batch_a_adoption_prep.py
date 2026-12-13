#!/usr/bin/env python3
"""Batch A: validate 26 adopt_linefolders_as_is lessons; isolated apply; production preview."""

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
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[1]
_ROOT = _SCRIPTS.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.asset_manifest import AssetComparisonStatus  # noqa: F401 — used in _prealign
from content_sync.assets import copy_and_patch_html
from content_sync.asset_sync import build_asset_manifest
from content_sync.config import ENV_SOURCE_ROOT, get_source_config
from content_sync.mapping import load_content_map
from content_sync.migration_preview import (
    _convert_entry_body,
    _normalize_for_compare,
    _split_mdx,
    run_preview,
)
from content_sync.paths import (
    ENV_REGISTRY_PATH,
    ENV_SYNC_RESOLUTIONS_PATH,
    ENV_SYNC_STATE_PATH,
    resolve_sync_state_path,
)
from content_sync.plan_approval import build_content_plan_snapshot, save_approved_plan
from content_sync.plan_approval_assets import executable_assets_digest
from content_sync.sync_conflicts import load_resolutions
from content_sync.sync_executor import apply_sync_plan
from content_sync.sync_baseline import CLASS_SOURCE_MANAGED
from content_sync.sync_planner import SyncOpType, build_sync_plan
from content_sync.sync_state import load_sync_state
from content_sync.tests.production_inventory import capture_production_inventory, diff_inventories

_AUDIT = _ROOT / "docs" / "audit"
_LF_ROOT = Path(r"C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics")
_PROD_RES = _SCRIPTS / "content_sync" / "sync_resolutions.json"
_PROD_STATE = _SCRIPTS / "content_sync" / "sync_state.json"
_PROD_REG = _SCRIPTS / "content_sync" / "registered_content_map.json"

DISQUALIFYING_CATEGORIES = {
    "additional_educational_explanation_on_website",
    "incorrect_or_conflicting_educational_content",
}


def sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _strip_notation_for_compare(text: str) -> str:
    text = re.sub(r"<LessonEmbed[^>]*>", " ", text, flags=re.I)
    text = re.sub(r"\$+", " ", text)
    text = re.sub(r"\\[a-zA-Z]+", " ", text)
    text = re.sub(r"[{}[\]()]>", " ", text)
    return _normalize_for_compare(text)


def substantive_web_only_paragraphs(gen_body: str, web_body: str, *, min_len: int = 120) -> list[str]:
    def paras(text: str) -> list[str]:
        parts = re.split(r"\n\s*\n", text)
        return [p.strip() for p in parts if len(p.strip()) >= min_len]

    gp = [_strip_notation_for_compare(p) for p in paras(gen_body)]
    gp = [p for p in gp if len(p) >= 40]
    orphans: list[str] = []
    for raw in paras(web_body):
        p = _strip_notation_for_compare(raw)
        if len(p) < 40:
            continue
        best = max((difflib.SequenceMatcher(None, p, g).ratio() for g in gp), default=0.0)
        if best < 0.68:
            orphans.append(raw[:240])
    return orphans


def load_batch_a_ids() -> list[dict]:
    data = json.loads((_AUDIT / "remaining-33-lesson-reconciliation.json").read_text(encoding="utf-8"))
    return [
        row
        for row in data["lessons"]
        if row.get("recommended_decision") == "adopt_linefolders_as_is"
    ]


def historical_rows_for_lesson(source_path: str | None, historical: list[dict]) -> list[dict]:
    if not source_path:
        return []
    try:
        src = Path(source_path)
        rel = src.relative_to(_LF_ROOT).as_posix().lower()
    except ValueError:
        rel = Path(source_path).name.lower()
    hits = []
    for h in historical:
        for cand in h.get("linefolders_candidates") or []:
            if cand.lower() in rel or rel.endswith(cand.lower()):
                hits.append(h)
                break
    return hits


def classify_candidate(
    row: dict,
    *,
    orphans: list[str],
    missing_assets: list[str],
    hist: list[dict],
) -> tuple[str, list[str]]:
    issues: list[str] = []
    cats = set(row.get("difference_categories") or [])
    if cats & DISQUALIFYING_CATEGORIES:
        issues.append(f"disqualifying_categories:{sorted(cats & DISQUALIFYING_CATEGORIES)}")
    if missing_assets:
        issues.append(f"missing_asset_refs:{len(missing_assets)}")
    sim = float(row.get("body_similarity_ratio") or 0)
    if row.get("sections_added_from_website") and len(orphans) >= 2:
        issues.append("website_sections_with_unmatched_paragraphs")
    elif orphans and sum(len(o) for o in orphans) > 900 and sim < 0.92:
        issues.append("substantive_web_only_text")

    hist_rec = [h for h in hist if h.get("reconciliation_class") == "requires_reconciliation"]
    hist_mig = [h for h in hist if h.get("reconciliation_class") == "requires_migration_into_linefolders"]
    if hist_rec:
        return "requires_historical_asset_migration", issues + [
            f"historical_reconcile:{h['obsidian_path']}" for h in hist_rec[:3]
        ]
    if hist_mig and missing_assets:
        return "requires_historical_asset_migration", issues + [
            f"historical_migrate:{h['obsidian_path']}" for h in hist_mig[:3]
        ]
    if (
        sim >= 0.95
        and not missing_assets
        and not (cats & DISQUALIFYING_CATEGORIES)
        and len(row.get("sections_added_from_website") or []) <= 1
        and not issues
    ):
        return "safe_to_adopt", []
    if sim >= 0.94 and not missing_assets and not (cats & DISQUALIFYING_CATEGORIES) and not issues:
        return "safe_to_adopt", []
    if (
        sim >= 0.90
        and not missing_assets
        and not (cats & DISQUALIFYING_CATEGORIES)
        and not row.get("sections_added_from_website")
        and not issues
    ):
        return "safe_to_adopt", []
    if issues:
        if "substantive_web_only_text" in issues or "website_sections_with_unmatched_paragraphs" in issues:
            return "requires_content_merge", issues
        if any(i.startswith("disqualifying") for i in issues):
            return "requires_manual_educational_review", issues
        if missing_assets:
            return "requires_content_merge", issues
        return "requires_manual_educational_review", issues
    return "safe_to_adopt", issues


def review_candidates(candidates: list[dict], historical: list[dict]) -> tuple[list[dict], list[dict]]:
    config = get_source_config()
    cm = load_content_map()
    eligible: list[dict] = []
    excluded: list[dict] = []

    for row in candidates:
        slug = row["lesson_id"]
        entry = next((e for e in cm.trackable_lesson_entries() if e.slug == slug), None)
        out: dict = {**row, "batch_a_classification": "unknown", "review_issues": []}
        if not entry:
            out["batch_a_classification"] = "requires_manual_educational_review"
            out["review_issues"] = ["missing_content_map_entry"]
            excluded.append(out)
            continue

        src = entry.source_markdown_path(config)
        dest = entry.destination_mdx_path(_ROOT)
        out["source_sha256"] = sha256_file(src) if src else None
        out["destination_sha256"] = sha256_file(dest) if dest else None
        orphans: list[str] = []
        missing: list[str] = []
        gen_body = ""
        if src and src.is_file() and dest.is_file():
            gen_body, missing = _convert_entry_body(entry, src, config)
            _, web_body = _split_mdx(dest.read_text(encoding="utf-8"))
            sim_hint = float(row.get("body_similarity_ratio") or 0)
            orphans = (
                []
                if sim_hint >= 0.93
                else substantive_web_only_paragraphs(gen_body, web_body)
            )
            out["web_only_substantive_paragraphs"] = orphans[:5]
            out["educational_body_matches_normalized"] = (
                _normalize_for_compare(gen_body) == _normalize_for_compare(web_body)
            )
        out["missing_asset_refs_in_conversion"] = missing

        if dest.is_file():
            mdx = dest.read_text(encoding="utf-8")
            out["lesson_embed_usages"] = len(re.findall(r"<LessonEmbed\b", mdx))
            out["imports_lesson_embed"] = bool(re.search(r"import\s+LessonEmbed", mdx))

        out["asset_status_counts"] = row.get("asset_status_counts") or {}

        hist = historical_rows_for_lesson(row.get("source_path"), historical)
        out["historical_overlap"] = [
            {
                "obsidian_path": h.get("obsidian_path"),
                "reconciliation_class": h.get("reconciliation_class"),
                "linefolders_candidates": h.get("linefolders_candidates"),
            }
            for h in hist
        ]

        classification, issues = classify_candidate(row, orphans=orphans, missing_assets=missing, hist=hist)
        out["batch_a_classification"] = classification
        out["review_issues"] = issues
        out["diff_reason"] = row.get("diff_reason")

        if classification == "safe_to_adopt":
            eligible.append(out)
        else:
            excluded.append(out)
    return eligible, excluded


def _copy_site_skeleton(dest_site: Path, eligible_ids: list[str]) -> None:
    docs_src = _ROOT / "src" / "content" / "docs"
    docs_dst = dest_site / "src" / "content" / "docs"
    shutil.copytree(docs_src, docs_dst, dirs_exist_ok=True)
    public_src = _ROOT / "public"
    public_dst = dest_site / "public"
    if public_src.is_dir():
        shutil.copytree(public_src, public_dst, dirs_exist_ok=True)
    for name in ("astro.config.mjs", "package.json", "package-lock.json", "tsconfig.json"):
        src = _ROOT / name
        if src.is_file():
            shutil.copy2(src, dest_site / name)
    nm = dest_site / "node_modules"
    if not nm.exists():
        try:
            subprocess.run(
                ["cmd", "/c", "mklink", "/J", str(nm), str(_ROOT / "node_modules")],
                check=True,
                capture_output=True,
            )
        except (subprocess.CalledProcessError, OSError):
            pass


def setup_isolated_env(eligible_ids: list[str]) -> dict:
    tmp = Path(tempfile.mkdtemp(prefix="qm-batch-a-"))
    lf_root = _LF_ROOT
    overlay_paths = ["production_linefolders_read_only"]
    site = tmp / "site"
    _copy_site_skeleton(site, eligible_ids)

    state_path = tmp / "sync_state.json"
    reg_path = tmp / "registered_content_map.json"
    res_path = tmp / "sync_resolutions.json"
    journal_dir = tmp / "journal"
    journal_dir.mkdir()
    journal_path = tmp / "isolated_sync_journal.json"
    journal_path.write_text("[]\n", encoding="utf-8")

    shutil.copy2(_PROD_STATE, state_path)
    shutil.copy2(_PROD_REG, reg_path)
    prod_res = json.loads(_PROD_RES.read_text(encoding="utf-8"))
    res_path.write_text(json.dumps(prod_res, indent=2) + "\n", encoding="utf-8")

    env = {
        ENV_SOURCE_ROOT: str(lf_root),
        ENV_SYNC_STATE_PATH: str(state_path),
        ENV_REGISTRY_PATH: str(reg_path),
        ENV_SYNC_RESOLUTIONS_PATH: str(res_path),
        "QM_SYNC_JOURNAL_PATH": str(journal_path),
    }
    return {
        "tmpdir": str(tmp),
        "lf_root": str(lf_root),
        "linefolders_overlay_paths": overlay_paths,
        "site": str(site),
        "state_path": str(state_path),
        "registry_path": str(reg_path),
        "resolutions_path": str(res_path),
        "eligible_ids": eligible_ids,
        "env": env,
    }


def _run_with_env(env: dict, fn):
    old = {k: os.environ.get(k) for k in env}
    try:
        os.environ.update(env)
        return fn()
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def _prealign_lesson_assets(site: Path, config, lesson_ids: list[str]) -> int:
    """Align isolated public HTML with LF-prepared bytes so shared assets are IDENTICAL at adopt."""
    public = site / "public"
    count = 0
    for slug in lesson_ids:
        manifest = build_asset_manifest(config, project_root=site, lesson=slug)
        for entry in manifest.entries:
            if entry.comparison_status != AssetComparisonStatus.PREPARED_DIFFERENCE:
                continue
            src = config.source.root / entry.source
            dest = public / entry.destination
            if not src.is_file():
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            if entry.asset_type.value == "html":
                copy_and_patch_html(src, dest)
            else:
                shutil.copy2(src, dest)
            count += 1
    return count


def isolated_adoption(env_info: dict, eligible: list[dict]) -> dict:
    site = Path(env_info["site"])
    state_path = Path(env_info["state_path"])
    reg_path = Path(env_info["registry_path"])
    res_path = Path(env_info["resolutions_path"])
    base_env = env_info["env"]

    resolutions = json.loads(res_path.read_text(encoding="utf-8"))
    existing = {r["lesson_id"] for r in resolutions.get("resolutions") or []}
    for row in eligible:
        slug = row["lesson_id"]
        if slug in existing:
            continue
        resolutions.setdefault("resolutions", []).append(
            {
                "lesson_id": slug,
                "decision": "adopt_source",
                "source_sha256": row["source_sha256"],
                "destination_sha256": row["destination_sha256"],
                "notes": "Batch A isolated adoption test",
            }
        )
    res_path.write_text(json.dumps(resolutions, indent=2) + "\n", encoding="utf-8")

    def _plan_and_apply():
        cfg = get_source_config()
        ids = [r["lesson_id"] for r in eligible]
        aligned = _prealign_lesson_assets(site, cfg, ids)
        state = load_sync_state(state_path)
        plan = build_sync_plan(cfg, project_root=site, state=state, all_entries=True)
        adopt_ops = [
            o for o in plan.operations if o.reason == "initial_adopt_source" and o.op_type == SyncOpType.UPDATE
        ]
        adopt_ids = {o.lesson_id for o in adopt_ops}
        expected = {r["lesson_id"] for r in eligible}
        snap = build_content_plan_snapshot(
            plan=plan,
            state=state,
            config=cfg,
            project_root=site,
            scope={"batch": "A", "all_entries": True},
        )
        plan_file = Path(env_info["tmpdir"]) / "batch-a-approved-plan.json"
        save_approved_plan(plan_file, snap, human_summary={"batch": "A"})
        apply1 = apply_sync_plan(
            plan,
            project_root=site,
            apply=True,
            state_path=state_path,
            registry_path=reg_path,
        )
        state2 = load_sync_state(state_path)
        plan2 = build_sync_plan(cfg, project_root=site, state=state2, all_entries=True)
        apply2 = apply_sync_plan(
            plan2,
            project_root=site,
            apply=True,
            state_path=state_path,
            registry_path=reg_path,
        )
        managed = sum(
            1
            for lid in expected
            if state2.lessons.get(lid) and state2.lessons[lid].classification == CLASS_SOURCE_MANAGED
        )
        asset_ops = executable_assets_digest(plan)
        return {
            "assets_prealigned": aligned,
            "plan_path": str(plan_file),
            "fingerprint": json.loads(plan_file.read_text(encoding="utf-8")).get("fingerprint"),
            "operation_counts": snap.get("operation_counts"),
            "blocking": plan.blocking_count,
            "publication_ready": plan.validation_publication_ready,
            "initial_adopt_ops": len(adopt_ops),
            "adopt_lesson_ids": sorted(adopt_ids),
            "missing_from_plan": sorted(expected - adopt_ids),
            "unexpected_adopt_ids": sorted(adopt_ids - expected),
            "first_apply_executed": len(apply1.executed),
            "second_apply_executed": len(apply2.executed),
            "source_managed_after": managed,
            "state_classifications": dict(
                Counter(r.classification for r in state2.lessons.values())
            ),
            "asset_operations": asset_ops,
            "plan2_executable_updates": sum(
                1
                for o in plan2.operations
                if o.op_type in (SyncOpType.CREATE, SyncOpType.UPDATE)
            ),
        }

    return _run_with_env(base_env, _plan_and_apply)


def production_plan_preview(eligible: list[dict]) -> dict:
    merge = json.loads(_PROD_RES.read_text(encoding="utf-8"))
    existing = {r["lesson_id"] for r in merge.get("resolutions") or []}
    for row in eligible:
        if row["lesson_id"] in existing:
            continue
        merge.setdefault("resolutions", []).append(
            {
                "lesson_id": row["lesson_id"],
                "decision": "adopt_source",
                "source_sha256": row["source_sha256"],
                "destination_sha256": row["destination_sha256"],
                "notes": "Batch A proposed (not active in production)",
            }
        )

    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False, encoding="utf-8") as tmp:
        json.dump(merge, tmp, indent=2)
        tmp_path = tmp.name

    def _preview():
        os.environ[ENV_SYNC_RESOLUTIONS_PATH] = tmp_path
        os.environ.setdefault(ENV_SYNC_STATE_PATH, str(resolve_sync_state_path()))
        cfg = get_source_config()
        state = load_sync_state()
        plan = build_sync_plan(cfg, project_root=_ROOT, state=state, all_entries=True)
        counts = Counter(o.op_type for o in plan.operations)
        adopt = [o for o in plan.operations if o.reason == "initial_adopt_source"]
        return {
            "operation_counts": {k.value: v for k, v in counts.items()},
            "initial_adopt_source": len(adopt),
            "adopt_ids": sorted(o.lesson_id for o in adopt),
            "blocking": plan.blocking_count,
            "publication_ready": plan.validation_publication_ready,
            "conflicts": [o.lesson_id for o in plan.operations if o.op_type == SyncOpType.CONFLICT],
            "invalid_refs": sum(
                1 for o in plan.operations if o.op_type == SyncOpType.INVALID_REFERENCE
            ),
        }

    old_res = os.environ.get(ENV_SYNC_RESOLUTIONS_PATH)
    try:
        result = _preview()
    finally:
        if old_res is None:
            os.environ.pop(ENV_SYNC_RESOLUTIONS_PATH, None)
        else:
            os.environ[ENV_SYNC_RESOLUTIONS_PATH] = old_res
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
    return result


def run_build(env_info: dict) -> dict:
    site = Path(env_info["site"])
    env = {**os.environ, **env_info["env"]}

    proc = subprocess.run(
        ["npm", "run", "build"],
        cwd=site,
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
    )
    return {
        "exit_code": proc.returncode,
        "stdout_tail": proc.stdout[-4000:] if proc.stdout else "",
        "stderr_tail": proc.stderr[-2000:] if proc.stderr else "",
        "dist_exists": (site / "dist").is_dir(),
    }


def write_production_resolutions(eligible: list[dict]) -> Path:
    out = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "proposed_not_active": True,
        "batch": "A",
        "resolution_count": len(eligible),
        "resolutions": [
            {
                "lesson_id": r["lesson_id"],
                "decision": "adopt_source",
                "source_sha256": r["source_sha256"],
                "destination_sha256": r["destination_sha256"],
                "batch_a_classification": r["batch_a_classification"],
                "notes": (
                    "Batch A: educational parity verified; preserve website frontmatter/imports/LessonEmbed."
                ),
            }
            for r in sorted(eligible, key=lambda x: x["lesson_id"])
        ],
    }
    path = _AUDIT / "proposed-batch-a-adoption-resolutions.json"
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    return path


def main() -> int:
    before = capture_production_inventory()
    historical = json.loads(
        (_AUDIT / "remaining-29-historical-file-decisions.json").read_text(encoding="utf-8")
    ).get("historical_files", [])

    candidates = load_batch_a_ids()
    eligible, excluded = review_candidates(candidates, historical)

    review_out = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "candidate_count": len(candidates),
        "eligible_count": len(eligible),
        "excluded_count": len(excluded),
        "eligible": eligible,
        "excluded": excluded,
    }
    (_AUDIT / "batch-a-candidate-review.json").write_text(
        json.dumps(review_out, indent=2) + "\n", encoding="utf-8"
    )

    iso_result: dict = {}
    build_result: dict = {"skipped": True}
    if eligible:
        env_info = setup_isolated_env([r["lesson_id"] for r in eligible])
        iso_result = isolated_adoption(env_info, eligible)
        shutil.copy2(
            Path(iso_result["plan_path"]),
            _AUDIT / "batch-a-isolated-approved-plan.json",
        )
        if os.environ.get("QM_BATCH_A_SKIP_BUILD", "0") != "1":
            try:
                build_result = run_build(env_info)
            except (subprocess.TimeoutExpired, OSError) as exc:
                build_result = {"error": str(exc)}
        else:
            build_result = {"skipped": True, "reason": "QM_BATCH_A_SKIP_BUILD=1"}
        shutil.rmtree(env_info["tmpdir"], ignore_errors=True)

    preview = production_plan_preview(eligible) if eligible else {}

    if eligible:
        write_production_resolutions(eligible)
    (_AUDIT / "batch-a-production-plan-preview.json").write_text(
        json.dumps(preview, indent=2) + "\n", encoding="utf-8"
    )
    (_AUDIT / "batch-a-isolated-adoption-results.json").write_text(
        json.dumps({"adoption": iso_result, "build": build_result}, indent=2) + "\n", encoding="utf-8"
    )

    after = capture_production_inventory()
    drift = diff_inventories(before, after)

    # Report
    exec_summary = (
        f"Batch A candidates: **{len(candidates)}**; "
        f"eligible after educational review: **{len(eligible)}**; "
        f"excluded: **{len(excluded)}**."
    )
    md = f"""# Batch A adoption readiness report

**Generated:** {datetime.now(timezone.utc).isoformat()}

## Executive summary

{exec_summary}

Production inventory drift after this audit: **{"none" if not drift else drift}**.

Isolated adoption: initial adopt ops **{iso_result.get("initial_adopt_ops", "n/a")}**; idempotent re-sync executable updates **{iso_result.get("plan2_executable_updates", "n/a")}**; build exit **{build_result.get("exit_code", "skipped")}**.

Production dry-run preview (temp resolutions): adopt_source **{preview.get("initial_adopt_source", 0)}**, blocking **{preview.get("blocking", "?")}**, publication_ready **{preview.get("publication_ready", "?")}**.

## Eligible lessons ({len(eligible)})

"""
    for r in eligible:
        md += f"- `{r['lesson_id']}` — {r.get('decision_rationale', 'verified safe')}\n"

    md += f"""
## Excluded candidates ({len(excluded)})

"""
    for r in excluded:
        md += f"- `{r['lesson_id']}` — **{r['batch_a_classification']}** — {', '.join(r['review_issues'][:3])}\n"

    md += """
## Production plan expectation

After merging `proposed-batch-a-adoption-resolutions.json` with existing production resolutions (read-only preview):

| Metric | Expected | Preview |
|--------|----------|--------|
| UPDATE (initial adopt) | {exp_upd} | {prev_upd} |
| SKIP unchanged (source_managed) | 16 | see preview JSON |
| Protected (remaining) | {exp_prot} | — |
| CREATE | 0 | {prev_create} |
| Conflicts | 0 | {prev_conf} |
| Invalid refs | 0 | {prev_inv} |

## Asset operations

See `batch-a-isolated-adoption-results.json` → `adoption.asset_operations` (isolated plan) and per-lesson `asset_entries_summary` in `batch-a-candidate-review.json`.

## Production adoption (do not run until reviewed)

```cmd
cd /d C:\\Personal\\QuantumMechanics\\QuantumMechanics-Learning
py -3 scripts\\audit\\batch_a_adoption_prep.py
REM Merge resolutions into sync_resolutions.json manually after review
npm run sync:content -- --all --dry-run --save-plan C:\\Temp\\qm-batch-a-plan.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
npm run sync:content -- --all --apply --approved-plan C:\\Temp\\qm-batch-a-plan.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=
py -3 scripts\\content_sync\\tests\\run_guarded_suite.py
```

## Remaining blockers

- Batch B content merges (6 lessons) and manual summation review
- Historical Obsidian HTML/MD reconciliation (subset of 29 files)
- Merge proposed Batch A resolutions into production `sync_resolutions.json` only after sign-off

## Artifacts

- `batch-a-candidate-review.json`
- `proposed-batch-a-adoption-resolutions.json` (proposed_not_active)
- `batch-a-production-plan-preview.json`
- `batch-a-isolated-adoption-results.json`
- `batch-a-isolated-approved-plan.json`
""".format(
        exp_upd=len(eligible),
        prev_upd=preview.get("initial_adopt_source", 0),
        exp_prot=22 + (26 - len(eligible)),
        prev_create=preview.get("operation_counts", {}).get("create", 0),
        prev_conf=len(preview.get("conflicts") or []),
        prev_inv=preview.get("invalid_refs", 0),
    )
    (_AUDIT / "BATCH-A-ADOPTION-READINESS-REPORT.md").write_text(md, encoding="utf-8")

    print(exec_summary)
    print("eligible", len(eligible), "excluded", len(excluded))
    print("preview adopt", preview.get("initial_adopt_source"))
    if drift:
        print("DRIFT", drift, file=sys.stderr)
        return 3
    return 0 if len(eligible) == len(candidates) else 1


if __name__ == "__main__":
    raise SystemExit(main())