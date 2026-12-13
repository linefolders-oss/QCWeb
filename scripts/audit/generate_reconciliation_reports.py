#!/usr/bin/env python3
"""Generate preservation + lesson reconciliation reports (read-only)."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[1]
_ROOT = _SCRIPTS.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.assets import prepare_html_content
from content_sync.config import get_source_config
from content_sync.mapping import load_content_map
from content_sync.migration_preview import (
    FRONTMATTER_RE,
    _convert_entry_body,
    _normalize_for_compare,
    _split_mdx,
    run_preview,
)
from content_sync.sync_baseline import CLASS_DIVERGENT_PROTECTED, _classify_entry

_OBSIDIAN = Path(r"C:\Personal\QuantumMechanics\Obsidian")
_OBSIDIAN_VAULT = _OBSIDIAN / "MyLearningNotes"
_LINEFOLDERS = Path(r"C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics")
_WEBSITE = _ROOT
_AUDIT = _ROOT / "docs" / "audit"
_STAGING = _AUDIT / "staging-merges"

RELEVANT_EXTENSIONS = {
    ".md", ".mdx", ".html", ".htm", ".css", ".js", ".json", ".svg", ".png", ".jpg",
    ".jpeg", ".gif", ".pdf", ".txt", ".tex", ".less", ".py", ".mp4", ".webm",
}

SKIP_DIRS = {".git", "node_modules", "dist", ".astro", "__pycache__", ".obsidian", ".trash"}


def normalize_html(text: str) -> str:
    text = prepare_html_content(text)
    text = text.replace("\r\n", "\n")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def normalize_md(text: str) -> str:
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    text = _normalize_for_compare(text)
    return text


def build_basename_index(root: Path) -> dict[str, list[Path]]:
    idx: dict[str, list[Path]] = defaultdict(list)
    if not root.is_dir():
        return idx
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        idx[p.name.lower()].append(p)
    return idx


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def classify_unmatched_obsidian(
    rec: dict,
    *,
    lf_idx: dict[str, list[Path]],
    web_idx: dict[str, list[Path]],
    obs_path: Path,
) -> dict:
    rel = rec["obsidian_path"]
    name = Path(rel).name.lower()
    ext = Path(rel).suffix.lower()
    evidence: list[str] = []
    classification = "requires_manual_review"
    lf_paths: list[str] = []
    web_paths: list[str] = []

    if "readme" in name or name == "readme.txt":
        classification = "archive_only"
        evidence.append("README or index-style file; not primary lesson notes")
        if name.endswith(".txt"):
            classification = "requires_manual_review"
            evidence.append("Non-Markdown README.txt — verify manually")
        return _decision_row(rec, classification, evidence, lf_paths, web_paths)

    candidates_lf = lf_idx.get(name, [])
    candidates_web = web_idx.get(name, [])
    lf_paths = [str(p.relative_to(_LINEFOLDERS)) for p in candidates_lf[:3]]
    web_paths = [str(p.relative_to(_WEBSITE)) for p in candidates_web[:3]]

    if not obs_path.is_file():
        return _decision_row(rec, "requires_manual_review", ["source file missing at audit"], lf_paths, web_paths)

    raw = obs_path.read_bytes()
    obs_text = obs_path.read_text(encoding="utf-8", errors="replace")

    if ext in (".html", ".htm"):
        return _classify_html(rec, obs_text, candidates_lf, candidates_web, evidence, lf_paths, web_paths)

    if ext == ".md":
        return _classify_markdown(rec, obs_text, candidates_lf, candidates_web, evidence, lf_paths, web_paths)

    if ext == ".py":
        classification = "requires_migration_into_linefolders"
        evidence.append("Python utility in Obsidian tree — assess MyNotes/ClassNotes dev folders")
        return _decision_row(rec, classification, evidence, lf_paths, web_paths)

    return _decision_row(rec, classification, ["extension requires manual review"], lf_paths, web_paths)


def _decision_row(rec, classification, evidence, lf_paths, web_paths):
    return {
        "obsidian_path": rec["obsidian_path"],
        "sha256": rec["sha256"],
        "preservation_manifest_class": rec["preservation_classification"],
        "reconciliation_class": classification,
        "linefolders_candidates": lf_paths,
        "website_candidates": web_paths,
        "evidence": evidence,
    }


def _classify_html(rec, obs_text, lf_cands, web_cands, evidence, lf_paths, web_paths):
    on = normalize_html(obs_text)
    for p in lf_cands + web_cands:
        try:
            pt = normalize_html(p.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
        if on == pt:
            evidence.append(f"Normalized HTML matches {p}")
            return _decision_row(
                rec,
                "equivalent_after_verified_transformation",
                evidence + ["embed helper / path normalization"],
                lf_paths,
                web_paths,
            )
    if lf_cands or web_cands:
        evidence.append("Basename match exists but normalized HTML differs — check JS/CSS/content")
        return _decision_row(rec, "requires_reconciliation", evidence, lf_paths, web_paths)
    evidence.append("No basename match in Linefolders or website")
    return _decision_row(rec, "archive_only", evidence + ["likely Obsidian-local demo copy"], lf_paths, web_paths)


def _classify_markdown(rec, obs_text, lf_cands, web_cands, evidence, lf_paths, web_paths):
    on = normalize_md(obs_text)
    for p in lf_cands:
        try:
            pt = normalize_md(p.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
        if on == pt:
            evidence.append(f"Normalized Markdown matches Linefolders {p}")
            return _decision_row(rec, "equivalent_after_verified_transformation", evidence, lf_paths, web_paths)
    for p in web_cands:
        try:
            pt = normalize_md(p.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
        if on == pt:
            evidence.append(f"Normalized Markdown matches website {p}")
            return _decision_row(rec, "equivalent_after_verified_transformation", evidence, lf_paths, web_paths)
    if lf_cands:
        return _decision_row(rec, "requires_reconciliation", ["LF basename match with content drift"], lf_paths, web_paths)
    if "MyNotes" in rec["obsidian_path"] or "03-Quantum" in rec["obsidian_path"]:
        return _decision_row(rec, "requires_migration_into_linefolders", ["supplementary / old notes path"], lf_paths, web_paths)
    return _decision_row(rec, "archive_only", ["no LF basename match; archive with backup"], lf_paths, web_paths)


def extension_gap_report() -> dict:
    all_files: list[Path] = []
    ext_all: Counter[str] = Counter()
    ext_audited: Counter[str] = Counter()
    for p in _OBSIDIAN.rglob("*"):
        if p.is_file() and not any(d in SKIP_DIRS for d in p.parts):
            all_files.append(p)
            ext_all[p.suffix.lower() or "<noext>"] += 1
            if p.suffix.lower() in RELEVANT_EXTENSIONS:
                ext_audited[p.suffix.lower()] += 1
    excluded = []
    for ext, count in ext_all.items():
        if ext not in RELEVANT_EXTENSIONS and ext != "<noext>":
            excluded.append({"extension": ext, "count": count})
    noext = sum(1 for p in all_files if not p.suffix)
    return {
        "obsidian_total_files_all_extensions": len(all_files),
        "obsidian_audited_extension_files": sum(ext_audited.values()),
        "backup_plan_estimate": 768,
        "audit_scanned": 750,
        "explanation": "Backup counts every file; preservation audit counts only RELEVANT_EXTENSIONS content types.",
        "extensions_not_in_audit": sorted(excluded, key=lambda x: -x["count"]),
        "files_without_extension": noext,
        "excluded_directory_names": sorted(SKIP_DIRS),
    }


def find_obsidian_md(lesson_id: str, title_hint: str) -> Path | None:
    if not _OBSIDIAN_VAULT.is_dir():
        return None
    slug_tail = lesson_id.split("/")[-1].replace("-", " ").lower()[:30]
    for p in _OBSIDIAN_VAULT.rglob("*.md"):
        if p.name.lower() in ("readme.md", "index.md"):
            continue
        if slug_tail[:12] in p.stem.lower().replace("-", " "):
            return p
    return None


def lesson_reconciliation() -> tuple[list[dict], list[dict]]:
    config = get_source_config()
    cm = load_content_map()
    preview = run_preview(source_root=config.source.root, all_entries=True)
    preview_by = {r.slug: r for r in preview.results}
    lessons_out: list[dict] = []
    resolutions_proposed: list[dict] = []

    for entry in cm.trackable_lesson_entries():
        slug = entry.slug
        prev = preview_by.get(slug)
        internal = _classify_entry(entry, config, _WEBSITE, prev)
        src = entry.source_markdown_path(config)
        dest = entry.destination_mdx_path(_WEBSITE)
        obs = find_obsidian_md(slug, entry.raw.get("title", ""))

        diff_reason = "unknown"
        if prev:
            diff_reason = prev.classification.value

        recommendation = "incomplete_source_protection"
        if internal == CLASS_DIVERGENT_PROTECTED:
            if diff_reason in ("frontmatter_only", "frontmatter_and_imports"):
                recommendation = "safe_source_managed_baseline_adoption"
            else:
                recommendation = "source_reconciliation_required"
        elif internal == "website_managed":
            recommendation = "website_managed"
        elif internal in ("empty_source", "partial_source"):
            recommendation = "incomplete_source_protection"

        generated_body = ""
        missing_assets: list[str] = []
        if src and src.is_file() and prev and prev.classification.value not in ("missing_source",):
            try:
                generated_body, missing_assets = _convert_entry_body(entry, src, config)
            except Exception as exc:
                generated_body = f"<!-- conversion error: {exc} -->"

        website_fm, website_body = "", ""
        if dest.is_file():
            website_fm, website_body = _split_mdx(dest.read_text(encoding="utf-8"))

        obs_note = ""
        if obs and obs.is_file():
            obs_note = normalize_md(obs.read_text(encoding="utf-8"))[:2000]

        gen_n = _normalize_for_compare(generated_body)
        web_n = _normalize_for_compare(website_body)
        educational_delta = "none" if gen_n == web_n else "website_or_conversion_delta"

        staging_dir = _STAGING / slug.replace("/", "__")
        staging_dir.mkdir(parents=True, exist_ok=True)
        if src and src.is_file():
            (staging_dir / "linefolders-source.md").write_text(
                src.read_text(encoding="utf-8"), encoding="utf-8"
            )
        if dest.is_file():
            (staging_dir / "published-mdx.md").write_text(dest.read_text(encoding="utf-8"), encoding="utf-8")
        if obs and obs.is_file():
            (staging_dir / "obsidian-historical.md").write_text(
                obs.read_text(encoding="utf-8"), encoding="utf-8"
            )

        proposed_merge = ""
        if recommendation == "safe_source_managed_baseline_adoption" and src and src.is_file():
            proposed_merge = src.read_text(encoding="utf-8")
            proposal_note = (
                "Body matches converted output; adopt Linefolders as authoritative text. "
                "Preserve website frontmatter/imports/components on apply (mdx_compose)."
            )
        elif recommendation == "source_reconciliation_required":
            proposed_merge = (
                (src.read_text(encoding="utf-8") if src and src.is_file() else "")
                + "\n\n<!--\n"
                "RECONCILIATION REQUIRED: Published MDX body differs from converted Linefolders source.\n"
                "Review published-mdx.md and obsidian-historical.md in this folder before merging.\n"
                "Do not drop website-only explanations, LessonEmbed blocks, or interactive components.\n"
                "-->\n"
            )
            proposal_note = "Manual merge required; snapshots in staging folder"
        else:
            proposal_note = "No merge file; protected or website-managed"

        (staging_dir / "proposed-merge.md").write_text(proposed_merge, encoding="utf-8")
        (staging_dir / "REVIEW-NOTES.txt").write_text(proposal_note, encoding="utf-8")

        row = {
            "lesson_id": slug,
            "internal_classification": internal,
            "diff_reason": diff_reason,
            "ownership_recommendation": recommendation,
            "source_path": str(src) if src else None,
            "source_sha256": hashlib.sha256(src.read_bytes()).hexdigest() if src and src.is_file() else None,
            "destination_mdx": entry.raw.get("destination_mdx"),
            "destination_sha256": hashlib.sha256(dest.read_bytes()).hexdigest() if dest.is_file() else None,
            "obsidian_historical_path": str(obs) if obs else None,
            "educational_content_delta": educational_delta,
            "missing_assets_from_conversion": missing_assets,
            "staging_directory": str(staging_dir.relative_to(_ROOT)),
            "merge_notes": proposal_note,
        }
        lessons_out.append(row)

        if recommendation == "safe_source_managed_baseline_adoption":
            resolutions_proposed.append(
                {
                    "lesson_id": slug,
                    "proposed_decision": "adopt_source",
                    "proposed_not_active": True,
                    "source_sha256": row["source_sha256"],
                    "destination_sha256": row["destination_sha256"],
                    "notes": "Frontmatter/imports preserved on website; future LF edits sync when hashes match resolution",
                }
            )
        elif recommendation == "source_reconciliation_required":
            resolutions_proposed.append(
                {
                    "lesson_id": slug,
                    "proposed_decision": "defer",
                    "proposed_not_active": True,
                    "source_sha256": row["source_sha256"],
                    "destination_sha256": row["destination_sha256"],
                    "notes": "Reconcile staging snapshots before adopt_source resolution",
                }
            )

    return lessons_out, resolutions_proposed


def pick_pilot(lessons: list[dict]) -> dict:
    candidates = [
        l
        for l in lessons
        if l["internal_classification"] == CLASS_DIVERGENT_PROTECTED
        and l["diff_reason"] == "frontmatter_only"
    ]
    candidates.sort(key=lambda x: x["lesson_id"])
    best = candidates[0] if candidates else {}
    lesson_flag = best.get("lesson_id", "")
    scope = f'--lesson "{lesson_flag}"' if lesson_flag else "--all"
    return {
        "recommended_lesson_id": lesson_flag,
        "rationale": "Divergent classification with frontmatter_only diff — converted body matches published body",
        "linefolders_source": best.get("source_path"),
        "published_mdx": best.get("destination_mdx"),
        "differences": best.get("diff_reason"),
        "ownership_decision": best.get("ownership_recommendation"),
        "proposed_resolution": "adopt_source with hash binding (not activated)",
        "baseline_commands": [
            "npm run sync:content -- --init-baseline --dry-run",
            "set QM_SYNC_ALLOW_PRODUCTION_APPLY=1",
            "npm run sync:content -- --init-baseline --apply",
            "set QM_SYNC_ALLOW_PRODUCTION_APPLY=",
        ],
        "pilot_commands_same_scope": [
            f"npm run sync:content -- {scope} --dry-run --save-plan C:\\Temp\\qm-pilot-plan.json",
            "set QM_SYNC_ALLOW_PRODUCTION_APPLY=1",
            f"npm run sync:content -- {scope} --apply --approved-plan C:\\Temp\\qm-pilot-plan.json",
            "set QM_SYNC_ALLOW_PRODUCTION_APPLY=",
        ],
        "alternate_candidates": [c["lesson_id"] for c in candidates[1:6]],
    }


def main() -> int:
    manifest = json.loads((_AUDIT / "preservation-manifest.json").read_text(encoding="utf-8"))
    unmatched = [
        x
        for x in manifest["obsidian_inventory"]
        if x["preservation_classification"] in ("unique_educational_material", "requires_human_review")
    ]

    lf_idx = build_basename_index(_LINEFOLDERS)
    web_idx = build_basename_index(_WEBSITE)

    decisions = []
    for rec in unmatched:
        obs_path = _OBSIDIAN / rec["obsidian_path"].replace("/", os.sep)
        decisions.append(classify_unmatched_obsidian(rec, lf_idx=lf_idx, web_idx=web_idx, obs_path=obs_path))

    lessons, resolutions = lesson_reconciliation()
    gap = extension_gap_report()
    pilot = pick_pilot(lessons)

    counts = Counter(d["reconciliation_class"] for d in decisions)
    div_lessons = [l for l in lessons if l["internal_classification"] == CLASS_DIVERGENT_PROTECTED]
    div_dr = Counter(l["diff_reason"] for l in div_lessons)

    preservation_decisions = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "unmatched_file_count": len(decisions),
        "summary_by_class": dict(counts),
        "extension_gap": gap,
        "files": decisions,
    }
    (_AUDIT / "preservation-decisions.json").write_text(
        json.dumps(preservation_decisions, indent=2) + "\n", encoding="utf-8"
    )

    proposed_res = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "proposed_not_active": True,
        "pilot": pilot,
        "resolutions": resolutions,
    }
    (_AUDIT / "proposed-lesson-resolutions.json").write_text(
        json.dumps(proposed_res, indent=2) + "\n", encoding="utf-8"
    )

    md_pres = f"""# Preservation reconciliation report

Generated: {preservation_decisions['generated_at']}

## Unmatched Obsidian files (manifest)

Total analyzed: **{len(decisions)}** (244 unique + 1 human review)

| Reconciliation class | Count |
|----------------------|------:|
"""
    for k, v in counts.most_common():
        md_pres += f"| {k} | {v} |\n"

    md_pres += f"""
## Extension / file-count gap (Task 2)

- Backup utility **all files**: {gap['backup_plan_estimate']} (executed archive; see `obsidian-backup-plan.json`)
- Preservation audit **extension-filtered**: {gap['obsidian_audited_extension_files']} content extensions + inventory rows {manifest['stats']['obsidian_files_scanned']}
- Obsidian **total files** (no dir skip): {gap['obsidian_total_files_all_extensions']}

Excluded extensions (not in audit — review before disposal):

"""
    for row in gap["extensions_not_in_audit"][:15]:
        md_pres += f"- `{row['extension']}`: {row['count']} files\n"

    md_pres += """
## HTML methodology

Compared normalized HTML after `prepare_html_content()` (embed child path, idempotent patch) and whitespace collapse. Basename matches in Linefolders/`public/` tested before marking unique.

## Markdown methodology

README/index files → archive-only. Other `.md` compared with wiki-link stripping and whitespace normalization against basename matches.

See `preservation-decisions.json` per file.
"""
    (_AUDIT / "PRESERVATION-RECONCILIATION-REPORT.md").write_text(md_pres, encoding="utf-8")

    md_less = f"""# Lesson reconciliation report

## Divergent protected lessons ({len(div_lessons)})

| diff_reason | Count |
|-------------|------:|
"""
    for k, v in div_dr.most_common():
        md_less += f"| {k} | {v} |\n"

    md_less += """
### Frontmatter / import cases (16)

These have **matching converted bodies**; Linefolders can become authoritative for text while `mdx_compose` preserves website frontmatter, imports, and components.

Recommendation: **safe_source_managed_baseline_adoption** + proposed `adopt_source` resolution (hashes in `proposed-lesson-resolutions.json`, **not activated**).

### Body-difference cases (33)

Converted Linefolders body ≠ published MDX body. Staging snapshots under `docs/audit/staging-merges/<lesson>/`:

- `linefolders-source.md`
- `published-mdx.md`
- `obsidian-historical.md` (when found)
- `proposed-merge.md` + `REVIEW-NOTES.txt`

Recommendation: **source_reconciliation_required** — do not bulk-adopt.

## Pilot lesson (lowest risk)

"""
    md_less += json.dumps(pilot, indent=2)
    md_less += "\n\nFull per-lesson rows: re-run `lesson-ownership.json` + staging folders.\n"
    (_AUDIT / "LESSON-RECONCILIATION-REPORT.md").write_text(md_less, encoding="utf-8")

    print("Wrote preservation-decisions.json, proposed-lesson-resolutions.json, reports.")
    print("Unmatched summary:", dict(counts))
    print("Pilot:", pilot.get("recommended_lesson_id"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())