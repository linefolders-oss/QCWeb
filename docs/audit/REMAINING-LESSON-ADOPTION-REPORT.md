# Remaining Low-Risk Lesson Adoption — Preparation Report

**Generated:** 2026-12-13 (UTC)  
**Status:** Preparation complete — **no production sync state, resolutions, MDX, or public assets were modified.**

## Executive summary

- **15 of 15** remaining `adopt_source` candidates pass fresh validation against current Linefolders and published site content.
- **Pilot Ch.05** remains `source_managed` and is excluded from the new resolution batch.
- **Isolated Essence Ch.03** (`03-linear-transformations-and-matrices`) full adoption workflow passed, including LessonEmbed preservation, incremental Markdown sync, HTML-only sync, and skip-unchanged idempotency.
- **Batch dry-run** with merged resolutions (existing Ch.05 pilot + 15 new) yields exactly **15** `initial_adopt_source` UPDATE operations and **no** other executable CREATE/UPDATE ops or conflicts.
- **Regression:** guarded suite (114 tests), Vitest (31), production build, and Playwright (4, including new Essence Ch.03 embed sizing) all pass with **zero production inventory drift**.

Artifacts:

| Artifact | Purpose |
|----------|---------|
| `docs/audit/adoption-candidate-validation.json` | Fresh per-lesson validation (SHA-256, assets, LessonEmbed) |
| `docs/audit/proposed-remaining-adoption-resolutions.json` | Dual-hash resolutions (**not activated**) |
| `docs/audit/remaining-batch-plan-preview.json` | Read-only `--all` plan preview summary |

---

## Task 1 — Candidate revalidation (15 lessons)

**Runner:** `py -3 scripts\audit\validate_remaining_adoptions.py`  
**Result:** `eligible=15`, `excluded=0`

### Criteria applied

For each candidate (from `proposed-lesson-resolutions.json`, minus pilot Ch.05):

- Source Markdown present and readable.
- Converted educational body matches published body (`frontmatter_only` / `frontmatter_and_imports` reconciliation classes only).
- Current **source** and **destination** MDX SHA-256 (recomputed; no stale hashes).
- Starlight frontmatter, imports, `<LessonEmbed>` usage, HTML/image asset manifest.
- State still `divergent_protected` (not already `source_managed`).

### Summary table

| # | Lesson ID | Classification | LessonEmbed | Assets (identical / drift) | Notes |
|---|-----------|----------------|-------------|----------------------------|-------|
| 1 | `…/02-linear-combinations-span-and-basis-vectors` | frontmatter_and_imports | 3 | 13 / 0 | Ready |
| 2 | `…/03-linear-transformations-and-matrices` | frontmatter_and_imports | 4 | 11 / **4 HTML** | Body match; 4 animations need LF-prepared HTML on first adopt |
| 3 | `…/04-matrix-multiplication-as-composition` | frontmatter_and_imports | 3 | 11 / **4 HTML** | Same HTML line-ending pattern as Ch.03–04 |
| 4 | `…/06-the-determinant` | frontmatter_and_imports | 3 | 13 / 0 | Ready |
| 5 | `…/07-inverse-matrices-column-space-and-null-space` | frontmatter_and_imports | 3 | 13 / 0 | Ready |
| 6 | `…/08-nonsquare-matrices-as-transformations-between-dimensions` | frontmatter_and_imports | 2 | 10 / 0 | Ready |
| 7 | `…/09-dot-products-and-duality` | frontmatter_and_imports | 3 | 13 / 0 | Ready |
| 8 | `…/10-cross-products` | frontmatter_and_imports | 3 | 13 / 0 | Ready |
| 9 | `…/11-cross-products-in-the-light-of-linear-transformations` | frontmatter_and_imports | 3 | 13 / 0 | Ready |
| 10 | `…/12-cramers-rule-explained-geometrically` | frontmatter_and_imports | 3 | 13 / 0 | Ready |
| 11 | `…/13-change-of-basis` | frontmatter_and_imports | 3 | 13 / 0 | Ready |
| 12 | `…/14-eigenvectors-and-eigenvalues` | frontmatter_and_imports | 4 | 14 / 0 | Ready |
| 13 | `…/15-a-quick-trick-for-computing-eigenvalues` | frontmatter_and_imports | 3 | 13 / 0 | Ready |
| 14 | `…/16-abstract-vector-spaces` | frontmatter_and_imports | 3 | 13 / 0 | Ready |
| 15 | `quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a-quick-revision` | frontmatter_and_imports | 0 | (see JSON) | Ready |

Full hashes, asset rows, and paths: `adoption-candidate-validation.json`.

### Reconciliation follow-ups

- **None excluded** for educational body mismatch.
- **Ch.03 and Ch.04:** `assets_prepared_drift: 4` (HTML `prepared_difference` — published bytes differ from LF-prepared semantic hash while **content is semantically aligned**). Initial adopt is expected to rewrite those four animation files per lesson; not a Markdown reconciliation blocker.

---

## Task 2 — Isolated LessonEmbed adoption (Essence Ch.03)

**Test:** `scripts/content_sync/tests/test_lesson03_embed_adoption_isolated.py` — **PASSED**

Workflow verified in isolated Linefolders + isolated site copy:

1. Baseline init (temp state/registry paths via env).
2. Hash-bound `adopt_source` resolution → `initial_adopt_source` UPDATE with approved plan.
3. `source_managed` classification; `LessonEmbed` import and embed `src` paths preserved.
4. Post-adopt: all animation HTML **semantic-prepared** hashes match Linefolders.
5. Source Markdown edit → body sync; embed refs unchanged.
6. Single source HTML demonstration edit → `assets changed` UPDATE; **MDX byte-identical** during HTML-only apply.
7. Repeat plan → `SKIP_UNCHANGED`, `files_written == 0`.
8. All lesson HTML assets `identical` in manifest after skip.

### Engineering fixes uncovered by this test (non-production)

| Area | Fix |
|------|-----|
| `run_asset_preview` / `build_sync_plan` | Pass `project_root` into asset manifest so isolated sites compare the correct `public/` tree (was always using production root). |
| `sync_executor` | Asset-only apply (`assets changed` / `asset_fingerprint_init`) skips MDX rewrite when source Markdown hash unchanged. |
| `asset_planning` / `sync_executor` | When any lesson asset source hash changed, do not block the lesson for sibling `destination_asset_modified` on unchanged assets. |

### Browser validation

Isolated temp site is not a full Astro tree; **browser checks run against the current production build**:

- **Playwright:** new case `Essence Ch.03 embed iframe sizing` in `tests/e2e/embed-resize.spec.ts` — **passed** (iframe height vs. document scroll height, slack &lt; 120px).
- Confirms existing `qm-embed-host` / child resize behavior on Ch.03’s published LessonEmbed demonstrations.

---

## Task 3 — Proposed adoption resolutions

**File:** `docs/audit/proposed-remaining-adoption-resolutions.json`  
**Generator:** `py -3 scripts\audit\generate_remaining_adoption_resolutions.py`

Each entry includes:

- `lesson_id`, classification, paths, **fresh** `source_sha256` / `destination_sha256`
- `asset_verification` (counts, `prepared_difference_destinations`)
- `expected_sync_operations` (`initial_adopt_source`, asset write estimate)
- `proposed_not_active: true` — **not** merged into `scripts/content_sync/sync_resolutions.json`

---

## Task 4 — Batch adoption strategy

### Recommended approach

**One reviewed batch** rather than 15 separate applies:

1. **Merge** the 15 proposed resolution objects into `scripts/content_sync/sync_resolutions.json` **alongside** the existing Ch.05 pilot entry (keep Ch.05 hashes as-is).
2. Run **`--all --dry-run --save-plan`** and confirm the saved plan’s executable operations are **only** the 15 `initial_adopt_source` UPDATEs (Ch.05 should `SKIP_UNCHANGED` as already `source_managed`).
3. Review approved plan fingerprint (`executable_assets` included per plan v2).
4. Single **`--all --apply --approved-plan`** with `QM_SYNC_ALLOW_PRODUCTION_APPLY=1`.

**Read-only preview already run:** `remaining-batch-plan-preview.json` — `initial_adopt_source_count: 15`, `non_adopt_executable_ops: []`, `conflicts: []`.

### Exact Windows CMD commands

```cmd
cd /d C:\Personal\QuantumMechanics\QuantumMechanics-Learning

REM 1) Revalidate (optional before activation)
py -3 scripts\audit\validate_remaining_adoptions.py
py -3 scripts\audit\generate_remaining_adoption_resolutions.py

REM 2) MANUAL: merge proposed-remaining-adoption-resolutions.json entries into
REM    scripts\content_sync\sync_resolutions.json (keep existing Ch.05 pilot block).
REM    Do NOT commit until you intend to ship adoption.

REM 3) Dry-run full batch and save plan
npm run sync:content -- --all --dry-run --save-plan C:\Temp\qm-remaining-adopt-plan.json

REM 4) Review C:\Temp\qm-remaining-adopt-plan.json (15 x initial_adopt_source only)

REM 5) Apply (production writes — only when ready)
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
npm run sync:content -- --all --apply --approved-plan C:\Temp\qm-remaining-adopt-plan.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=

REM 6) Verify status
npm run sync:content -- --all --dry-run

REM 7) Regression
py -3 scripts\content_sync\tests\run_guarded_suite.py
npm run test
npm run build
npm run test:browser
```

**Optional read-only batch preview (Python, no npm):**

```cmd
py -3 scripts\audit\preview_remaining_batch_plan.py
```

---

## Task 5 — Regression verification

| Check | Result |
|-------|--------|
| `py -3 scripts\content_sync\tests\run_guarded_suite.py` | **114 passed**, zero production inventory drift |
| `npm run test` | **31 passed** |
| `npm run build` | **Success** |
| `npm run test:browser` | **4 passed** (incl. Essence Ch.03 embed sizing) |

---

## Task 6 — Recommended production adoption sequence

1. **Essence 02** (identical assets only; LessonEmbed smoke) — lowest asset risk after pilot pattern.
2. **Essence 03–04** — expect **4 HTML writes each** on adopt; spot-check animations after apply.
3. **Essence 06–16** — bulk of remaining Essence lessons (mostly zero HTML drift).
4. **QM module-07 wrap-up part A** — single non-Essence candidate; verify no module-shared asset surprises in saved plan `executable_assets`.

Re-run `npm run sync:content -- --all --dry-run` after each wave if you prefer smaller approved plans; the **single batch** above is still safe if the saved plan matches preview.

---

## Remaining blockers

| Blocker | Owner | Notes |
|---------|-------|-------|
| **Activation** | Human review | Merge `proposed-remaining-adoption-resolutions.json` into production `sync_resolutions.json` |
| **Ch.01 / other protected lessons** | Future reconciliation | Still `divergent_protected` without resolutions — unchanged by this batch |
| **Essence Ch.03–04 HTML** | Expected on adopt | Not educational drift; LF-prepared HTML normalization |

---

## Restrictions observed

- No production sync apply, baseline re-init, MDX/public/Linefolders edits, Supabase, commit, push, merge, or deploy.
- Proposed resolutions remain in `docs/audit/` only.

## Related audit docs

- `LESSON-RECONCILIATION-REPORT.md` — original 16-lesson adoption set
- `PILOT-SYNCHRONIZATION-REPORT.md`, `PILOT-SYNCHRONIZATION-FIX-REPORT.md`, `PILOT-ASSET-SYNCHRONIZATION-REPORT.md` — Ch.05 pilot and asset fingerprint behavior