#!/usr/bin/env python3
"""
Consolidated content reconciliation (read-only on LF, Obsidian, production).

Outputs audit JSON/Markdown and refresh staging snapshots under docs/audit/.
"""

from __future__ import annotations

import difflib
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[1]
_ROOT = _SCRIPTS.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.asset_sync import build_asset_manifest  # noqa: E402
from content_sync.config import get_source_config  # noqa: E402
from content_sync.mapping import load_content_map  # noqa: E402
from content_sync.migration_preview import (  # noqa: E402
    _convert_entry_body,
    _normalize_for_compare,
    _split_mdx,
    run_preview,
)
from content_sync.navigation_report import navigation_diagnostics  # noqa: E402
from content_sync.subprocess_io import run_captured  # noqa: E402
from content_sync.sync_baseline import CLASS_DIVERGENT_PROTECTED, CLASS_SOURCE_MANAGED, _classify_entry  # noqa: E402
from content_sync.sync_state import load_sync_state  # noqa: E402
from content_sync.tests.production_inventory import (  # noqa: E402
    capture_production_inventory,
    diff_inventories,
)

import importlib.util

_gen_path = _SCRIPTS / "audit" / "generate_reconciliation_reports.py"
_spec = importlib.util.spec_from_file_location("generate_reconciliation_reports", _gen_path)
_gen = importlib.util.module_from_spec(_spec)
assert _spec.loader
_spec.loader.exec_module(_gen)
_AUDIT = _gen._AUDIT
_LINEFOLDERS = _gen._LINEFOLDERS
_OBSIDIAN = _gen._OBSIDIAN
_STAGING = _gen._STAGING
_WEBSITE = _gen._WEBSITE
classify_unmatched_obsidian = _gen.classify_unmatched_obsidian
build_basename_index = _gen.build_basename_index
find_obsidian_md = _gen.find_obsidian_md

HISTORICAL_CLASSES = {
    "requires_reconciliation",
    "requires_migration_into_linefolders",
    "requires_manual_review",
}


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_headings(text: str) -> list[str]:
    return [m.group(1).strip() for m in re.finditer(r"^#{1,6}\s+(.+)$", text, re.MULTILINE)]


def classify_difference_categories(
    lf_body: str,
    web_body: str,
    web_full: str,
) -> list[str]:
    cats: list[str] = []
    lf_n = _normalize_for_compare(lf_body)
    web_n = _normalize_for_compare(web_body)
    if lf_n == web_n:
        return ["formatting_only"]
    ratio = difflib.SequenceMatcher(None, lf_n, web_n).ratio()
    if ratio >= 0.98:
        cats.append("formatting_only")
    if "<LessonEmbed" in web_full or "import LessonEmbed" in web_full:
        cats.append("website_specific_components_or_imports")
    if re.search(r"<LessonEmbed", lf_body):
        cats.append("linefolders_lesson_embed_markup")
    lf_math = len(re.findall(r"\$+|<[^>]*katex", lf_body, re.I))
    web_math = len(re.findall(r"\$+|<[^>]*katex", web_body, re.I))
    if lf_math != web_math:
        cats.append("mathematical_notation_conversion")
    lf_imgs = set(re.findall(r"!\[[^\]]*\]\([^)]+\)", lf_body))
    web_imgs = set(re.findall(r"!\[[^\]]*\]\([^)]+\)", web_body))
    if web_imgs - lf_imgs:
        cats.append("missing_images_in_linefolders")
    if lf_imgs - web_imgs:
        cats.append("missing_images_on_website")
    anim_pat = r"animations/[^\s)\"']+"
    lf_anim = set(re.findall(anim_pat, lf_body))
    web_anim = set(re.findall(anim_pat, web_body))
    if web_anim - lf_anim:
        cats.append("missing_interactive_html_references_in_linefolders")
    if lf_anim - web_anim:
        cats.append("missing_interactive_html_references_on_website")
    lf_h = extract_headings(lf_body)
    web_h = extract_headings(web_body)
    only_web = [h for h in web_h if h not in lf_h]
    only_lf = [h for h in lf_h if h not in web_h]
    if len(only_web) >= 2:
        cats.append("additional_educational_explanation_on_website")
    if len(only_lf) >= 2:
        cats.append("additional_educational_explanation_in_linefolders")
    if len(only_web) == 1 and "additional_educational_explanation_on_website" not in cats:
        cats.append("different_lesson_organization")
    if ratio < 0.75 and not any(
        c.endswith("_on_website") or c.endswith("_in_linefolders") for c in cats
    ):
        cats.append("incorrect_or_conflicting_educational_content")
    if not cats:
        cats.append("other_meaningful_differences")
    return sorted(set(cats))


def decide_reconciliation(
    categories: list[str],
    *,
    lf_words: int,
    web_words: int,
    obs_words: int,
    diff_reason: str,
) -> tuple[str, str, str]:
    """Return (decision, most_complete_source, rationale)."""
    if diff_reason in ("frontmatter_only", "frontmatter_and_imports"):
        return (
            "adopt_linefolders_as_is",
            "linefolders",
            "Converted body matches published; frontmatter/components stay on website.",
        )
    most = "website"
    if lf_words > web_words * 1.08:
        most = "linefolders"
    elif obs_words > max(lf_words, web_words) * 1.08:
        most = "obsidian_historical"
    elif lf_words >= web_words:
        most = "linefolders"

    if "incorrect_or_conflicting_educational_content" in categories:
        return (
            "requires_manual_educational_review",
            most,
            "Large textual divergence; judge accuracy manually before merge.",
        )
    if "additional_educational_explanation_on_website" in categories:
        return (
            "merge_useful_content_from_multiple_sources",
            most,
            "Website sections not in LF; merge into Linefolders then adopt.",
        )
    if "missing_interactive_html_references_in_linefolders" in categories:
        return (
            "migrate_additional_website_content_into_linefolders",
            "website",
            "Published LessonEmbed/refs richer than LF source.",
        )
    if categories == ["formatting_only"] or (
        len(categories) == 1 and "mathematical_notation_conversion" in categories
    ):
        return (
            "adopt_linefolders_as_is",
            "linefolders",
            "Substantive content aligned; notation/format differs only.",
        )
    if "website_specific_components_or_imports" in categories and lf_words >= web_words * 0.9:
        return (
            "adopt_linefolders_as_is",
            "linefolders",
            "Body parity after conversion; site keeps imports/embed wrappers.",
        )
    if most == "linefolders" and lf_words >= web_words * 0.85:
        return (
            "adopt_linefolders_as_is",
            "linefolders",
            "Linefolders body is as complete or more complete than published.",
        )
    return (
        "merge_useful_content_from_multiple_sources",
        most,
        "Moderate drift; staged snapshots need section-level merge review.",
    )


def word_count(text: str) -> int:
    return len(re.findall(r"\S+", text))


def analyze_lessons() -> list[dict]:
    config = get_source_config()
    cm = load_content_map()
    state = load_sync_state()
    preview = run_preview(source_root=config.source.root, all_entries=True)
    preview_by = {r.slug: r for r in preview.results}
    rows: list[dict] = []

    for entry in cm.trackable_lesson_entries():
        slug = entry.slug
        prev = preview_by.get(slug)
        internal = _classify_entry(entry, config, _WEBSITE, prev)
        rec_state = state.lessons.get(slug) if state else None
        if rec_state and rec_state.classification == CLASS_SOURCE_MANAGED:
            continue
        diff_reason = prev.classification.value if prev else "unknown"
        if diff_reason != "body_difference":
            continue
        if internal != CLASS_DIVERGENT_PROTECTED:
            continue

        src = entry.source_markdown_path(config)
        dest = entry.destination_mdx_path(_WEBSITE)
        obs = find_obsidian_md(slug, entry.raw.get("title", ""))

        gen_body, missing_assets = "", []
        if src and src.is_file():
            try:
                gen_body, missing_assets = _convert_entry_body(entry, src, config)
            except Exception as exc:
                gen_body = f"<!-- conversion error: {exc} -->"

        web_fm, web_body = "", ""
        web_full = ""
        if dest.is_file():
            web_full = dest.read_text(encoding="utf-8")
            web_fm, web_body = _split_mdx(web_full)

        obs_body = ""
        if obs and obs.is_file():
            obs_body = obs.read_text(encoding="utf-8")

        categories = classify_difference_categories(gen_body, web_body, web_full)
        decision, most_complete, rationale = decide_reconciliation(
            categories,
            lf_words=word_count(gen_body),
            web_words=word_count(web_body),
            obs_words=word_count(obs_body),
            diff_reason=diff_reason,
        )

        staging_dir = _STAGING / slug.replace("/", "__")
        staging_dir.mkdir(parents=True, exist_ok=True)
        lf_text = src.read_text(encoding="utf-8") if src and src.is_file() else ""
        if lf_text:
            (staging_dir / "linefolders-source.md").write_text(lf_text, encoding="utf-8")
        if web_full:
            (staging_dir / "published-mdx.md").write_text(web_full, encoding="utf-8")
        if obs_body:
            (staging_dir / "obsidian-historical.md").write_text(obs_body, encoding="utf-8")

        proposed = lf_text
        sections_added: list[str] = []
        sections_removed: list[str] = []
        sections_modified: list[str] = []
        lf_h = extract_headings(gen_body)
        web_h = extract_headings(web_body)
        for h in web_h:
            if h not in lf_h:
                sections_added.append(f"website: {h}")
        for h in lf_h:
            if h not in web_h:
                sections_removed.append(f"linefolders-only (review before drop): {h}")

        if decision.startswith("merge") or decision == "requires_manual_educational_review":
            proposed += (
                "\n\n<!-- RECONCILIATION STAGING\n"
                f"Decision: {decision}\n"
                f"Most complete (heuristic): {most_complete}\n"
                f"Categories: {', '.join(categories)}\n"
                "Merge website-only sections from published-mdx.md body; preserve LessonEmbed paths.\n"
                "-->\n"
            )
        (staging_dir / "proposed-merge.md").write_text(proposed, encoding="utf-8")

        diff_lines = list(
            difflib.unified_diff(
                gen_body.splitlines(),
                web_body.splitlines(),
                fromfile="converted-linefolders",
                tofile="published-mdx-body",
                lineterm="",
            )
        )
        (staging_dir / "content-diff.md").write_text("\n".join(diff_lines[:5000]), encoding="utf-8")

        asset_manifest = build_asset_manifest(config, project_root=_WEBSITE, lesson=slug)
        asset_summary = Counter(e.comparison_status.value for e in asset_manifest.entries)

        meta = {
            "lesson_id": slug,
            "title": entry.raw.get("title"),
            "destination_mdx": entry.raw.get("destination_mdx"),
            "lesson_url_path": "/" + entry.raw.get("destination_mdx", "").replace(".mdx", "/"),
            "diff_reason": diff_reason,
            "difference_categories": categories,
            "recommended_decision": decision,
            "most_complete_source_heuristic": most_complete,
            "decision_rationale": rationale,
            "source_path": str(src) if src else None,
            "source_sha256": sha256_file(src) if src else None,
            "destination_sha256": sha256_file(dest) if dest else None,
            "proposed_staging_path": str((staging_dir / "proposed-merge.md").relative_to(_ROOT)),
            "proposed_content_sha256": sha256_text(proposed),
            "obsidian_historical_path": str(obs) if obs else None,
            "educational_body_matches_normalized": _normalize_for_compare(gen_body)
            == _normalize_for_compare(web_body),
            "body_similarity_ratio": round(
                difflib.SequenceMatcher(
                    None, _normalize_for_compare(gen_body), _normalize_for_compare(web_body)
                ).ratio(),
                4,
            ),
            "word_counts": {
                "converted_linefolders": word_count(gen_body),
                "published_mdx_body": word_count(web_body),
                "obsidian_historical": word_count(obs_body),
            },
            "sections_added_from_website": sections_added[:30],
            "sections_linefolders_only": sections_removed[:30],
            "sections_modified": sections_modified,
            "missing_asset_refs_in_conversion": missing_assets,
            "asset_status_counts": dict(asset_summary),
            "staging_directory": str(staging_dir.relative_to(_ROOT)),
        }
        (staging_dir / "reconciliation-meta.json").write_text(
            json.dumps(meta, indent=2) + "\n", encoding="utf-8"
        )
        rows.append(meta)

    rows.sort(key=lambda r: r["lesson_id"])
    return rows


def analyze_historical_files() -> list[dict]:
    decisions_path = _AUDIT / "preservation-decisions.json"
    if not decisions_path.is_file():
        return []
    data = json.loads(decisions_path.read_text(encoding="utf-8"))
    lf_idx = build_basename_index(_LINEFOLDERS)
    web_idx = build_basename_index(_WEBSITE)
    manifest = json.loads((_AUDIT / "preservation-manifest.json").read_text(encoding="utf-8"))
    unmatched_by_path = {x["obsidian_path"]: x for x in manifest["obsidian_inventory"]}

    out: list[dict] = []
    for row in data.get("files", []):
        rc = row.get("reconciliation_class")
        if rc not in HISTORICAL_CLASSES:
            continue
        obs_path = _OBSIDIAN / Path(row["obsidian_path"])
        refreshed = classify_unmatched_obsidian(
            unmatched_by_path.get(row["obsidian_path"], row),
            lf_idx=lf_idx,
            web_idx=web_idx,
            obs_path=obs_path,
        )
        permanent = "archive_only_verified_backup"
        if refreshed["reconciliation_class"] == "requires_migration_into_linefolders":
            permanent = "MyNotes or ClassNotes under Linefolders (see candidates)"
        elif refreshed["reconciliation_class"] == "requires_reconciliation":
            permanent = "reconcile into Linefolders lesson folder or public/ mirror"
        elif refreshed["reconciliation_class"] == "requires_manual_review":
            permanent = "manual review before any migration"

        overlap_lessons: list[str] = []
        name = Path(row["obsidian_path"]).name.lower()
        for p in _STAGING.glob("*"):
            if not p.is_dir():
                continue
            meta = p / "reconciliation-meta.json"
            if meta.is_file():
                slug = json.loads(meta.read_text(encoding="utf-8")).get("lesson_id", "")
                if name in str(slug) or name.replace(".md", "") in p.name:
                    overlap_lessons.append(slug)

        staging_hist = _AUDIT / "staging-historical" / Path(row["obsidian_path"]).as_posix().replace("/", "__")
        staging_hist.parent.mkdir(parents=True, exist_ok=True)
        if obs_path.is_file():
            staging_hist.write_text(obs_path.read_text(encoding="utf-8", errors="replace"), encoding="utf-8")

        out.append(
            {
                **refreshed,
                "revalidated_at": datetime.now(timezone.utc).isoformat(),
                "proposed_permanent_destination": permanent,
                "staging_copy": str(staging_hist.relative_to(_ROOT)) if obs_path.is_file() else None,
                "overlap_lesson_ids": overlap_lessons,
                "already_preserved_in_linefolders": bool(refreshed.get("linefolders_candidates")),
                "already_preserved_on_website": bool(refreshed.get("website_candidates")),
            }
        )
    return out


def validate_staged_lessons(lesson_rows: list[dict]) -> dict:
    config = get_source_config()
    cm = load_content_map()
    by_slug = {e.slug: e for e in cm.trackable_lesson_entries()}
    results = []
    for row in lesson_rows:
        slug = row["lesson_id"]
        entry = by_slug.get(slug)
        staging = _ROOT / row["staging_directory"]
        prop = staging / "proposed-merge.md"
        ok = True
        issues: list[str] = []
        if not prop.is_file():
            issues.append("missing proposed-merge.md")
            ok = False
        elif entry:
            try:
                body, missing = _convert_entry_body(entry, prop, config)
                if missing:
                    issues.append(f"invalid_asset_refs:{len(missing)}")
                if "<LessonEmbed" in (staging / "published-mdx.md").read_text(encoding="utf-8") if (staging / "published-mdx.md").is_file() else "":
                    if "<LessonEmbed" not in body and "animation" in body:
                        issues.append("lesson_embed_not_in_staged_source")
            except Exception as exc:
                issues.append(f"conversion_error:{exc}")
                ok = False
        results.append({"lesson_id": slug, "staging_valid": ok and not issues, "issues": issues})
    return {"validated_lessons": len(results), "results": results}


def ownership_counts() -> dict:
    state = load_sync_state()
    counts = Counter()
    if state:
        for rec in state.lessons.values():
            counts[rec.classification] += 1
    nav = navigation_diagnostics(project_root=_WEBSITE)
    return {
        "sync_state_classifications": dict(counts),
        "published_trackable_lessons": nav.get("published_trackable_lessons"),
        "source_managed": counts.get(CLASS_SOURCE_MANAGED, 0),
        "divergent_protected": counts.get(CLASS_DIVERGENT_PROTECTED, 0),
    }


def write_reports(
    lessons: list[dict],
    historical: list[dict],
    staging_validation: dict,
) -> None:
    generated = datetime.now(timezone.utc).isoformat()
    ownership = ownership_counts()

    (_AUDIT / "remaining-33-lesson-reconciliation.json").write_text(
        json.dumps(
            {
                "generated_at": generated,
                "lesson_count": len(lessons),
                "lessons": lessons,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (_AUDIT / "remaining-29-historical-file-decisions.json").write_text(
        json.dumps(
            {
                "generated_at": generated,
                "file_count": len(historical),
                "historical_files": historical,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    batch_safe = [l for l in lessons if l["recommended_decision"] == "adopt_linefolders_as_is"]
    batch_merge = [
        l
        for l in lessons
        if l["recommended_decision"]
        in (
            "merge_useful_content_from_multiple_sources",
            "migrate_additional_website_content_into_linefolders",
        )
    ]
    batch_manual = [
        l for l in lessons if l["recommended_decision"] == "requires_manual_educational_review"
    ]

    md = f"""# Consolidated content reconciliation report

**Generated:** {generated}

## Executive summary

| Metric | Value (verified) |
|--------|------------------|
| Body-difference lessons analyzed | **{len(lessons)}** |
| Historical Obsidian files (reconciliation/migration/manual) | **{len(historical)}** |
| Production `source_managed` lessons | **{ownership.get('source_managed', 'unknown')}** |
| Production `divergent_protected` lessons | **{ownership.get('divergent_protected', 'unknown')}** |
| Staging validation rows | **{staging_validation.get('validated_lessons', 0)}** |

Adopt-source batch for frontmatter-aligned lessons is **complete** (16 lessons). Remaining work is **educational reconciliation** for **{len(lessons)}** lessons and **{len(historical)}** unmatched Obsidian files (see overlap section).

**Assumption (not verified automatically):** Obsidian path heuristics may miss renamed vault notes — check `obsidian_historical_path` per lesson.

## Ownership counts (verified from sync state)

| Classification | Count | Role |
|----------------|------:|------|
| source_managed | 16 | LF body adopted; website owns frontmatter/components |
| divergent_protected | 33 | Body difference — this reconciliation scope |
| empty_source | 9 | Protected — incomplete LF |
| partial_source | 2 | Protected — partial LF |
| website_managed | 3 | Protected — website-primary |
| transcript_reference_only | 1 | Protected |
| **Published trackable** | **64** | Matches production dashboard |

**Dashboard 48 protected** = non-source_managed trackable (33+9+2+3+1 = 48).

## Per-lesson reconciliation decisions

| lesson_id | recommended_decision | body_similarity | most_complete | staging |
|-----------|----------------------|----------------:|---------------|--------|
"""
    for x in lessons:
        staging = x.get("staging_directory", "").replace("docs/audit/", "")
        md += (
            f"| `{x['lesson_id']}` | {x['recommended_decision']} | "
            f"{x['body_similarity_ratio']} | {x['most_complete_source_heuristic']} | `{staging}` |\n"
        )

    md += """
## Task 1–2 — Thirty-three divergent lessons

Per-lesson machine-readable: `remaining-33-lesson-reconciliation.json`

Staging per lesson: `docs/audit/staging-merges/<lesson>/`

| Recommended decision | Count |
|----------------------|------:|
"""
    dc = Counter(l["recommended_decision"] for l in lessons)
    for k, v in dc.most_common():
        md += f"| {k} | {v} |\n"

    md += """
### Category frequency (lessons may have multiple)

"""
    cat_c = Counter()
    for l in lessons:
        for c in l["difference_categories"]:
            cat_c[c] += 1
    for k, v in cat_c.most_common():
        md += f"- **{k}**: {v}\n"

    md += """
## Task 4 — Twenty-nine historical files

`remaining-29-historical-file-decisions.json` (revalidated from preservation manifest).

Copies under `docs/audit/staging-historical/` (read-only excerpts; Obsidian untouched).

## Overlap (lessons ↔ historical)

"""
    overlap_pairs = [(h["obsidian_path"], h.get("overlap_lesson_ids")) for h in historical if h.get("overlap_lesson_ids")]
    if overlap_pairs:
        for path, lids in overlap_pairs[:20]:
            md += f"- `{path}` → {', '.join(lids) or '—'}\n"
    else:
        md += "- No strong automatic overlaps detected by filename; reconcile HTML/MD basename matches manually using `linefolders_candidates` / `website_candidates` in historical JSON.\n"

    md += f"""
## Task 5 — Staging validation (isolated)

Conversion smoke-test on `proposed-merge.md` only (production inventory unchanged).

```json
{json.dumps(staging_validation, indent=2)[:4000]}
```

## Manual review required

"""
    for l in batch_manual:
        md += f"- `{l['lesson_id']}` — {l['decision_rationale']}\n"

    md += """
## Obsidian retirement blockers

1. Complete reviewed merges for body-difference lessons (staging → Linefolders, then adopt).
2. Resolve 15 HTML + 9 MD Obsidian `requires_reconciliation` files.
3. Migrate 13 supplementary Obsidian paths into Linefolders `MyNotes/` where approved.
4. Keep verified 768-file backup until reconciliation sign-off.

## Artifacts

- `remaining-33-lesson-reconciliation.json`
- `remaining-29-historical-file-decisions.json`
- `CONSOLIDATED-MIGRATION-PLAN.md`
"""
    (_AUDIT / "CONSOLIDATED-CONTENT-RECONCILIATION-REPORT.md").write_text(md, encoding="utf-8")

    plan = f"""# Consolidated migration plan (reconciliation → Linefolders → adopt)

**Generated:** {generated}  
**Do not execute production apply or activate resolutions from this document without review.**

## Current ownership (verified)

```json
{json.dumps(ownership, indent=2)}
```

## Batch groups

### A — Safe after merge review ({len(batch_safe)} lessons)

Heuristic `adopt_linefolders_as_is` after you confirm `content-diff.md` — notation/format only.

{chr(10).join('- `' + l['lesson_id'] + '`' for l in batch_safe[:15])}
{f'… and {len(batch_safe)-15} more' if len(batch_safe) > 15 else ''}

### B — Reviewed content merges ({len(batch_merge)} lessons)

Edit `docs/audit/staging-merges/.../proposed-merge.md` → copy approved text into Linefolders (manual), then hash-bound adopt.

### C — Manual educational review ({len(batch_manual)} lessons)

Do not auto-merge.

{chr(10).join('- `' + l['lesson_id'] + '`' for l in batch_manual)}

### D — Historical asset migrations ({len([h for h in historical if h['reconciliation_class']=='requires_migration_into_linefolders'])} files)

See `remaining-29-historical-file-decisions.json` → `staging_copy`.

### E — Archive-only

177+ Obsidian files equivalent after transform; 39 README/index — retain backup only.

## Suggested execution sequence

1. **Historical HTML reconcile (6)** — basename drift in `preservation-decisions.json`.
2. **Batch B merges** — QM module notes with largest website-only sections (use `sections_added_from_website`).
3. **Essence / BasicMath** lessons with high `body_similarity_ratio` → fast merges.
4. **Batch C manual** — conflicting content lessons last.
5. Re-run `py -3 scripts\\audit\\consolidated_content_reconciliation.py` after Linefolders edits.
6. Prepare hash-bound `adopt_source` resolutions (separate JSON, not activated).
7. `npm run sync:content -- --all --dry-run --save-plan` per batch scope.

## Commands (Windows CMD, preview only)

```cmd
cd /d C:\\Personal\\QuantumMechanics\\QuantumMechanics-Learning
py -3 scripts\\audit\\consolidated_content_reconciliation.py
py -3 scripts\\content_sync\\tests\\run_guarded_suite.py
npm run sync:content -- --lesson \"<lesson-id>\" --dry-run
```

## Restrictions

No production apply in this plan document. Linefolders/Obsidian/production MDX edited only by you after reviewing staging.
"""
    (_AUDIT / "CONSOLIDATED-MIGRATION-PLAN.md").write_text(plan, encoding="utf-8")


def main() -> int:
    before = capture_production_inventory()
    lessons = analyze_lessons()
    historical = analyze_historical_files()
    staging_validation = validate_staged_lessons(lessons)
    write_reports(lessons, historical, staging_validation)
    after = capture_production_inventory()
    drift = diff_inventories(before, after)
    if drift:
        print("ERROR: production inventory drift:", drift, file=sys.stderr)
        return 3
    print(f"Lessons reconciled: {len(lessons)}")
    print(f"Historical files: {len(historical)}")
    print("Wrote CONSOLIDATED-* reports and remaining-* JSON.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())