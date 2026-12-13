#!/usr/bin/env python3
"""Fresh hash-bound resolutions for remaining eligible lessons + dry-run plan preview."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[1]
_ROOT = _SCRIPTS.parent
_AUDIT = _ROOT / "docs" / "audit"
_OUT_RES = _AUDIT / "proposed-final-adoption-resolutions.json"
_OUT_PLAN = _AUDIT / "final-adoption-plan-preview.json"
_PLAN_TMP = Path(r"C:\Temp\qm-final-adoption-plan.json")
_MDX_TMP = Path(r"C:\Temp\qm-final-adoption-mdx")

if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.config import get_source_config  # noqa: E402
from content_sync.mapping import load_content_map  # noqa: E402
from content_sync.mdx_compose import preserve_frontmatter_replace_body  # noqa: E402
from content_sync.migration_preview import _convert_entry_body  # noqa: E402
from content_sync.paths import ENV_SYNC_RESOLUTIONS_PATH  # noqa: E402
from content_sync.plan_approval import build_content_plan_snapshot, fingerprint_snapshot, save_approved_plan  # noqa: E402
from content_sync.shared_asset_reconciliation import DECISION_RECONCILE_PREPARED_ASSET  # noqa: E402
from content_sync.sync_conflicts import load_resolutions  # noqa: E402
from content_sync.sync_planner import build_sync_plan  # noqa: E402
from content_sync.sync_report import summarize_plan  # noqa: E402
from content_sync.sync_state import load_sync_state  # noqa: E402

ELIGIBLE_PROTECTED = [
    "basic-mathematics/summation",
    "quantum-mechanics/module-02-mathematical-foundations-part-a/linear-algebra-refresher",
    "quantum-mechanics/module-02-mathematical-foundations-part-a/mathematical-foundations-part-a",
    "quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a",
    "quantum-mechanics/module-04-qc-foundations-continued/qc-foundations-part-c",
    "quantum-mechanics/supplementary/classical-bits-and-reversibility",
    "quantum-mechanics/supplementary/glossary",
    *[
        f"quantum-mechanics/module-01-pre-course/{s}"
        for s in (
            "01-introduction-to-linear-algebra",
            "02-scalars-and-vectors",
            "03-vector-operations",
            "04-matrices",
            "05-matrix-operations",
            "06-linear-equations",
            "07-important-formulas",
            "08-worked-examples",
            "09-questions-to-revise",
        )
    ],
]

REMAINING_PROTECTED = {
    "quantum-mechanics/supplementary/why-quantum-computing": "partial_source: Linefolders note is the Old-Notes series edition (relative .md navigation); website edition is adapted",
    "quantum-mechanics/supplementary/chaining-x-and-h-gates": "partial_source: Old-Notes series edition; ../assets/images paths and .md navigation are not website-ready",
    "quantum-mechanics/supplementary/gate-geometry-on-the-unit-circle": "website_managed: no Linefolders source",
    "quantum-mechanics/supplementary/using-interactive-lessons": "website_managed: no Linefolders source",
    "quantum-mechanics/supplementary/archival-lecture-sources": "website_managed: no Linefolders source",
    "quantum-mechanics/supplementary/qc-foundations-part-b-deutsch-intro": "transcript_reference_only: Linefolders holds the transcript; website page is a curated summary",
}


def compile_proposed_mdx(plan, cfg, cm) -> dict:
    """Render each UPDATE/CREATE as it would be written and compile it with @mdx-js/mdx + KaTeX."""
    shutil.rmtree(_MDX_TMP, ignore_errors=True)
    by_slug = cm.by_slug()
    rendered: list[str] = []
    for op in plan.operations:
        if op.op_type.value not in ("update", "create"):
            continue
        entry = by_slug[op.lesson_id]
        body, _ = _convert_entry_body(entry, entry.source_markdown_path(cfg), cfg)
        dest = _ROOT / "src" / "content" / "docs" / entry.raw["destination_mdx"]
        existing = dest.read_text(encoding="utf-8") if dest.is_file() else ""
        out = _MDX_TMP / entry.raw["destination_mdx"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(preserve_frontmatter_replace_body(existing, body), encoding="utf-8")
        rendered.append(op.lesson_id)
    report = _MDX_TMP / "compile-report.json"
    proc = subprocess.run(
        ["node", str(_SCRIPTS / "audit" / "compile_mdx_check.mjs"), str(_MDX_TMP), "--json", str(report)],
        cwd=_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    results = json.loads(report.read_text(encoding="utf-8"))["results"] if report.is_file() else []
    return {
        "rendered_lessons": len(rendered),
        "compiled": sum(1 for r in results if r["compiled"]),
        "syntax_errors": [r for r in results if r["syntax_error"]],
        "katex_errors": {
            Path(r["file"]).relative_to(_MDX_TMP).as_posix(): r["katex_errors"]
            for r in results
            if r["katex_errors"]
        },
        "compiler_exit_code": proc.returncode,
    }


def sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    cfg = get_source_config()
    state = load_sync_state()
    cm = load_content_map()
    existing = load_resolutions()
    existing_ids = set(existing.keys())
    new_rows: list[dict] = []

    for slug in ELIGIBLE_PROTECTED:
        entry = next(e for e in cm.trackable_lesson_entries() if e.slug == slug)
        src = entry.source_markdown_path(cfg)
        dest = _ROOT / "src" / "content" / "docs" / entry.raw["destination_mdx"]
        sh = sha256_file(src) if src else None
        dh = sha256_file(dest)
        if not sh or not dh:
            new_rows.append({"lesson_id": slug, "error": "missing source or destination"})
            continue
        if slug in existing_ids:
            continue
        new_rows.append(
            {
                "lesson_id": slug,
                "decision": "adopt_source",
                "source_sha256": sh,
                "destination_sha256": dh,
                "proposed_not_active": True,
                "notes": "Final migration batch: Linefolders reconciled; preserve website frontmatter/embeds.",
            }
        )

    merged = []
    prod_path = _SCRIPTS / "content_sync" / "sync_resolutions.json"
    prod = json.loads(prod_path.read_text(encoding="utf-8"))
    for r in prod["resolutions"]:
        merged.append(r)
    for r in new_rows:
        if "error" not in r:
            merged.append(r)

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "proposed_not_active": True,
        "new_resolution_count": sum(1 for r in new_rows if "error" not in r),
        "total_resolution_count": len(merged),
        "remaining_protected": REMAINING_PROTECTED,
        "resolutions": merged,
    }
    _OUT_RES.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    temp_res = _AUDIT / "sync_resolutions.final-preview.json"
    active_rows = prod["resolutions"] + [
        {k: v for k, v in r.items() if k != "proposed_not_active"} for r in merged[len(prod["resolutions"]) :]
    ]
    temp_res.write_text(json.dumps({"resolutions": active_rows}, indent=2) + "\n", encoding="utf-8")
    os.environ[ENV_SYNC_RESOLUTIONS_PATH] = str(temp_res)
    try:
        plan = build_sync_plan(cfg, project_root=_ROOT, state=state, all_entries=True)
        snap = build_content_plan_snapshot(
            plan=plan,
            state=state,
            config=cfg,
            project_root=_ROOT,
            scope={"all": True, "module": None, "chapter": None, "lesson": None, "new_only": False},
        )
        fp = fingerprint_snapshot(snap)
        summary = summarize_plan(plan)
        ops = [o.to_dict() for o in plan.operations]
        preview = {
            "generated_at": payload["generated_at"],
            "plan_fingerprint": fp,
            "summary": summary,
            "publication_ready": plan.validation_publication_ready,
            "blocking_count": plan.blocking_count,
            "operations": [
                {k: o[k] for k in ("op_type", "lesson_id", "reason", "blocking")} for o in ops
            ],
            "mdx_compile": compile_proposed_mdx(plan, cfg, cm),
        }
        _OUT_PLAN.write_text(json.dumps(preview, indent=2) + "\n", encoding="utf-8")
        _PLAN_TMP.parent.mkdir(parents=True, exist_ok=True)
        save_approved_plan(_PLAN_TMP, snap, human_summary=summary)
    finally:
        os.environ.pop(ENV_SYNC_RESOLUTIONS_PATH, None)

    print(f"Wrote {_OUT_RES} (+{payload['new_resolution_count']} new)")
    print(f"Plan preview: {_OUT_PLAN}")
    print(f"Approved plan artifact: {_PLAN_TMP}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())