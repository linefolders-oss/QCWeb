# Pilot synchronization fix report

**Date:** 2026-12-13  
**Lesson:** `basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations`  
**Scope:** Idempotent repeat sync + permanent `source_managed` ownership after hash-bound adoption (isolated environments only; production not modified).

---

## Root cause — repeated `UPDATE` / `fingerprint invalidation`

After the first successful apply, lessons remained classified as **`divergent_protected`** and the planner continued to treat **`adopt_source`** resolutions as ongoing authorization for every sync.

Skip logic required **`published_mdx_sha256 == prepared_body_sha256`**, but prepared hashes are **normalized body-only** digests while published hashes are **full MDX file** digests (frontmatter + imports + body). That condition never held for real Starlight lessons, so repeat runs fell through to **`UPDATE`** with reason **`fingerprint invalidation`** even when source, destination, and prepared body were unchanged.

Secondary factors:

- **Global** `converter_fingerprint` / `mapping_fingerprint` on the plan could mark `fingerprint_changed` without per-lesson drift; lessons were updated instead of skipped.
- Apply updated per-lesson hashes but did not **transition classification** or record **consumed adoption** in state.
- Executor always wrote MDX even when composed output was **byte-identical** to the existing file.

---

## Fix summary

| Area | Change |
|------|--------|
| **Planner** | Skip when recorded `source_sha256`, `published_mdx_sha256`, and `prepared_body_sha256` match current values — independent of full-file vs body hash comparison. |
| **Planner** | Pending **initial** `adopt_source` (resolution present, not yet consumed) still plans `UPDATE` for **state-only adoption** when content already matches. |
| **Planner** | Ongoing Linefolders edits use **`source_managed`** / **`equivalent_source_managed`** — not perpetual resolution override. |
| **Executor** | On first adopt from `divergent_protected`: set `classification` → **`source_managed`**, store **`adoption_resolution_digest`**, validate resolution hashes only for that transition. |
| **Executor** | Skip MDX file write when `preserve_frontmatter_replace_body` output is unchanged. |
| **Executor** | Refresh global fingerprints on apply when lessons or files change; skip state file write on apply when only `SKIP_UNCHANGED` ops and fingerprints already match. |
| **Executor** | Restore prior sync state on failed transactions (with journal/registry rollback). |
| **Config** | `QM_SYNC_RESOLUTIONS_PATH` for isolated resolution files (no production JSON patch). |
| **State** | New field `adoption_resolution_digest` on `LessonSyncRecord`. |

**Files touched:** `sync_planner.py`, `sync_executor.py`, `sync_conflicts.py`, `sync_state.py`, `sync_baseline.py`, `paths.py`, `tests/test_adoption_lifecycle.py`, `scripts/audit/verify_obsidian_backup_full.py`.

---

## Resolution lifecycle (production)

1. Human adds a **hash-bound** `adopt_source` entry to `sync_resolutions.json` (initial review).
2. Reviewed **`--dry-run --save-plan`** + **`--apply --approved-plan`** (same scope).
3. Apply transitions lesson to **`source_managed`** and records **`adoption_resolution_digest`** in `sync_state.json`.
4. The JSON resolution remains an **auditable record**; it is **not** consulted for routine incremental updates.
5. Further Linefolders edits sync via normal **`source_managed`** planning — **no** manual hash edits to `sync_resolutions.json`.
6. Stale initial adoption (resolution hashes ≠ live files at apply time) is **rejected** while still `divergent_protected`.
7. Manual MDX edits → **`CONFLICT`** / destination protection while source is unchanged.

---

## Isolated pilot results (after fix)

`test_adoption_lifecycle.TestAdoptionLifecycle.test_pilot_full_lifecycle_idempotent`:

| Step | Result |
|------|--------|
| Baseline → `divergent_protected` | Pass |
| Initial `initial_adopt_source` plan | Pass |
| Ownership → `source_managed` + digest | Pass |
| 3× repeat sync (no edits) | `skip_unchanged`, **0** MDX writes, **no** state save |
| Linefolders edit → apply | Pass |
| Second LF edit (resolution unchanged) | Pass |
| Manual MDX edit | Blocking **conflict** |

Repeat-sync write count: **0** (was **1** unnecessary MDX write).

---

## Obsidian backup verification (full)

`python scripts/audit/verify_obsidian_backup_full.py` → `C:\Temp\qm-obsidian-backup-full-verify.json`

| Metric | Value |
|--------|------:|
| Live vault files | 768 |
| Archive files | 768 |
| Missing / unexpected paths | 0 |
| SHA-256 mismatches | 0 |
| **full_match** | **true** |

---

## Regression tests

| Suite | Result |
|-------|--------|
| `python -m unittest discover -s scripts/content_sync/tests -p "test_*.py" -v` | **97 OK** (+3 adoption tests) |
| `npm test` | **31 OK** |
| `npm run sync:validate -- --repo-only` | **OK** |
| `npm run build` | **OK** |
| `npm run test:browser` | **3 OK** |

---

## Production pilot commands (unchanged scope; human gates only)

```cmd
cd C:\Personal\QuantumMechanics\QuantumMechanics-Learning
npm run sync:content -- --init-baseline --dry-run
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
npm run sync:content -- --init-baseline --apply
set QM_SYNC_ALLOW_PRODUCTION_APPLY=

REM After adding hash-bound adopt_source resolution for the pilot lesson:
npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --dry-run --save-plan C:\Temp\qm-pilot-plan.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --apply --approved-plan C:\Temp\qm-pilot-plan.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=

npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --dry-run
```

After adoption, repeat dry-run should show **`skip_unchanged`** without editing resolution hashes.

---

## `publication_ready` with `--lesson` scope (2026-12-13)

**Cause:** `build_asset_manifest()` treated only `--module`, `--chapter`, and `--all` as valid scopes. A `--lesson` plan left the asset manifest empty and added `global_conflicts: "Specify --module, --chapter, or --all"`, so `manifest_publication_ready()` returned False even with zero blocking lesson operations.

**Fix:** Pass `lesson` into `build_asset_manifest`, `run_asset_preview`, and `select_lesson_entries`. MDX reference validation runs for the scoped lesson; pilot assets (2 HTML, 1 image) are inspected.

---

## Remaining blockers

- Production baseline, resolution activation, and pilot apply are still **human-gated** (not executed in this fix).
- **33** body-difference lessons remain `defer` — not eligible for `adopt_source` without reconciliation.
- **LessonEmbed** import preservation is covered by existing `mdx_compose` + asserted on lesson 03 metadata; full isolated adopt for that lesson is recommended before batch frontmatter/import adoptions.