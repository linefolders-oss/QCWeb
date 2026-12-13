# Final content migration report

**Generated:** 2026-12-13 (post–Batch A build repair and Linefolders reconciliation prep)  
**Updated:** 2026-12-13 — final consolidated adoption plan (sections 10–17 supersede sections 4–7 and 9)  
**Archived:** 2026-12-13 — staging snapshots, Linefolders backups, intermediate plans/resolutions and the one-time `scripts/audit/*` tools referenced below were moved to `C:\Personal\QuantumMechanics\Archive\Repository-Cleanup-20261213T145913Z` (see its `MANIFEST.json`).

---

## 1. Build failure — root cause and repair

### Symptoms
`npm run build` failed with Acorn/MDX parse error at `basic-mathematics/products.mdx:1300` (`\text{Number of computational basis states}`), after Batch A adoption.

### Root causes (converter, not lesson content)

| Defect | Mechanism | Fix |
|--------|-----------|-----|
| **LaTeX line breaks** | `apply_qm_math_pipeline` replaced every `\[` with `$$`, including the `\[` in `\\[4pt]` (aligned row spacing), splitting display math and leaving `4pt]` outside math fences. | `convert_latex_display_delimiters()` uses `(?<!\\)\\[` / `(?<!\\)\\]` so `\\[4pt]` is preserved. |
| **MDX `{` in display math** | Multiline `$$\n\text{…}\n$$` exposes `{` to the MDX expression parser. | `escape_mdx_curly_braces_in_display_math()` doubles `{`/`}` inside `$$…$$` (e.g. `\text{{…}}`). |
| **Broken image rewrites** | `rewrite_images()` used typo `]](../images/` (extra `]`), so `../images/…` was never rewritten to public URLs after re-sync. | Corrected to `](../images/`. |

### Repair apply (authorized, source-managed only)
Two approved plans (production `QM_SYNC_ALLOW_PRODUCTION_APPLY=1`):

1. **Converter math fix** — 20 lessons `UPDATE` (`state_alignment`).
2. **Image rewrite fix** — 8 additional lessons `UPDATE`.

Artifacts: `C:\Temp\repair-mdx-converter-plan.json`, `C:\Temp\repair-mdx-converter-plan-v2.json`.

### Affected lessons (MDX regenerated)
All QM `source_managed` lessons whose prepared body changed (20 + 8 overlap; **28 writes** total across two applies). Essence chapters were unchanged (essence pipeline). **Corruption signature** (`\n$$\n4pt]`) was found only on **products**; other lessons benefited from brace escaping and image URLs.

### Build / browser / validate (after repair)
| Check | Result |
|-------|--------|
| `npm run build` | **Pass** |
| `npm run sync:validate` | **Pass** (`production_build`, `dist_embeds` OK) |
| `npm run test:browser` | **4/4 pass** |
| `py -3 scripts\content_sync\tests\run_guarded_suite.py` | **130/130** pass |
| `npm run sync:learning` | **NO CHANGES TO APPLY** |

KaTeX Unicode subscript warnings (₁, ₂) remain warnings only.

### Regression tests added
- `test_qm_math_preserves_latex_line_break_spacing`
- `test_qm_math_mdx_escapes_text_braces_in_display_math`
- `test_image_path_rewrite` asserts no `(../images/` left in output
- `test_map_supplementary_assets_images_flatten` (asset mapping)

---

## 2. Supplementary asset mapping

**Defect:** `assets/images/<file>` under MyNotes mapped to  
`quantum-mechanics/supplementary/images/assets/images/<file>`.

**Fix:** In `map_source_asset_to_destination()`, when `dest_base` ends with `/images` and source is `assets/images/…`, destination is `…/images/<file>` (flat Phase-7 layout). URLs under `/quantum-mechanics/supplementary/images/` unchanged.

---

## 3. Linefolders migration (Priority 2)

**Backup:** `docs/audit/linefolders-backup-20261213T114834Z` (all overwritten sources copied before edit).

**Orchestrator:** `scripts/audit/final_content_migration.py`  
**Run log:** `docs/audit/final-content-migration-run.json`

| Action | Count | Details |
|--------|------:|---------|
| **Batch B merges** installed | **6** | linear-algebra-refresher, mathematical-foundations-part-a, qc-foundations-part-a, qc-foundations-part-c, classical-bits-and-reversibility, glossary — from `staging-merges/.../proposed-merge.md` |
| **Module 01 backfill** | **9** | Published MDX bodies copied into empty LF notes (no new teaching content invented) |
| **Historical Obsidian files** | **29** | **26** archive-only (already in LF); **1** manual review (`embed/README.txt`); **2** skipped (no LF candidate) |

**Not migrated (intentional):**
- **`basic-mathematics/summation`** — educational conflict; manual review (Batch C).
- **`why-quantum-computing`**, **`gate-geometry-on-the-unit-circle`** — partial_source; remain protected pending review.
- **3 website-managed** + **1 transcript-only** — unchanged identities.

---

## 4. Consolidated adoption plan (superseded by section 15)

**Resolutions (proposed, not active in production `sync_resolutions.json`):**  
`docs/audit/proposed-final-adoption-resolutions.json`  
- Preserves existing **80** production resolutions (42 lesson + 38 asset).  
- Adds **15** new `adopt_source` rows (6 Batch B + 9 module 01) with fresh hashes.

**Preview (temp resolutions env):** `docs/audit/final-adoption-plan-preview.json`

| Metric | Value |
|--------|------:|
| Plan fingerprint | `fd9abf153f0ef285fabb603df751b0cf25d2952ffb17b9a7bca4cfc537b2ddab` |
| UPDATE (with resolutions) | **6** |
| SKIP_UNCHANGED | **42** |
| PROTECTED | **16** |
| Blocking | **0** |
| publication_ready | **true** |

**Approved-plan artifact (for your review):** `C:\Temp\qm-final-adoption-plan.json`

Module 01 lessons are hash-bound in the proposed JSON; after you activate resolutions, re-run dry-run to confirm `initial_adopt_source` / UPDATE ops before apply.

---

## 5. Windows CMD — remaining adoption (after you merge resolutions)

```cmd
cd /d C:\Personal\QuantumMechanics\QuantumMechanics-Learning

REM 1) Merge proposed-final-adoption-resolutions.json into scripts\content_sync\sync_resolutions.json
REM    (manual edit or approved merge tool — do not duplicate keys)

REM 2) Preview
npm run sync:content -- --all --dry-run

REM 3) Save reviewed plan
py -3 scripts\sync-content.py --all --dry-run --save-plan C:\Temp\qm-final-adoption-plan.json

REM 4) Apply (only after review)
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
py -3 scripts\sync-content.py --all --apply --approved-plan C:\Temp\qm-final-adoption-plan.json

REM 5) Validate
npm run sync:learning
npm run sync:validate
npm run build
npm run test:browser
```

---

## 6. Genuine unresolved decisions (your review)

1. **Summation** — conflicting normalized bodies; do not auto-adopt.
2. **Partial-source supplementary** — why-quantum-computing, gate-geometry-on-the-unit-circle.
3. **Website-managed** lessons — keep website-primary workflow.
4. **Obsidian `embed/README.txt`** — manual review before any LF copy.
5. **Module 01** — backfilled from published MDX; confirm you accept website text as Linefolders source before adopt resolutions go live.

---

## 7. Obsidian retirement blockers

- Verified backup (**768** files) remains authoritative archive.
- Historical unique HTML/markdown already mirrored in Linefolders or website; redundant Obsidian copies stay in backup only.
- No Obsidian or backup deletion performed.

---

## 8. Code files changed (summary)

- `scripts/content_sync/qm_converter.py` — math delimiters, MDX braces, image rewrite typo  
- `scripts/content_sync/asset_discovery.py` — supplementary image flattening  
- `scripts/content_sync/shared_asset_reconciliation.py` — empty-scope false positives (prior task)  
- Tests: `test_migration_phase3.py`, `test_asset_sync.py`, `test_shared_asset_reconciliation.py`  
- Automation: `scripts/audit/final_content_migration.py`, `scripts/audit/generate_final_adoption_plan.py`

---

## 9. Current production state

- **42** lessons `source_managed` (build-valid MDX after repair apply).
- **22** lessons protected / non-managed until final adoption merge.
- Sync dashboard: **NO CHANGES TO APPLY** (no pending executable ops without new resolutions).
- Production inventory drift during guarded suite: **zero**.

---

## 10. Why 15 resolutions produced only 6 UPDATEs (resolved)

| Cause | Effect | Fix |
|-------|--------|-----|
| The planner returned `PROTECTED` for `empty_source` / `partial_source` **before** it looked at resolutions | The 9 Module 01 `adopt_source` rows were ignored | `sync_planner.py`: an incomplete-source lesson now goes to `initial_adopt_source` **only** when its resolution is bound to **both** the live source hash and the live destination hash, and the source converts. In every other case it stays `PROTECTED`. |
| The executor only moved `divergent_protected` lessons to `source_managed` | Adopted Module 01 lessons would have stayed `empty_source` | `sync_executor.py`: `empty_source` / `partial_source` now get the same stale-hash checks and the same ownership transition. |
| The `module_01_placeholder` profile ignored the source and emitted `> Placeholder topic page` | Adoption would have **replaced published pages with stubs** | `migration_preview.py`: non-empty Module 01 notes are passed through unchanged; empty notes still produce the stub. |
| The backfill added a second `# Title` heading | Each note had a duplicate H1 | Removed from the 9 Linefolders notes (backup `linefolders-backup-20261213T120932Z`) and from `final_content_migration.py`. |

Sync state was not edited by hand, and the baseline was not reinitialized.

New tests in `tests/test_incomplete_source_adoption.py`:
- No resolution → `PROTECTED`.
- Resolution bound to the source hash only → `PROTECTED`.
- Source changed after the resolution was written → `PROTECTED`.
- Resolution bound to both hashes → adopt → `source_managed` → `SKIP_UNCHANGED`.

## 11. Converter defects found by real MDX compilation

The site was compiled with `@mdx-js/mdx` + `remark-gfm` + `remark-math` + `rehype-katex`, using `scripts/audit/compile_mdx_check.mjs`.

- **Current published MDX: 669 KaTeX errors in 23 lessons.**
- HEAD before the repair: 62 errors.

The build still passes because KaTeX renders its errors inline.

| Defect (`qm_converter`) | Example | Fix |
|---|---|---|
| Braces doubled inside `$$…$$` (added during the repair) | `\begin{{bmatrix}}` → *Environment name should contain only text* (629 errors) | Removed. remark-math tokenizes `$…$` and `$$…$$` before MDX expressions, so braces need no escaping. |
| `{` → `\lbrace` inside inline math | `\frac\lbrace 1\rbrace…` renders wrongly with no error | Removed. |
| Inline `$…$` containing `\frac{` promoted to `\n$$\n…\n$$\n` | Broke list items, causing an Acorn error in qc-foundations-part-c | The QM pipeline now calls `normalize_single_line_display_math(..., promote_inline=False)`. The essence pipeline is unchanged. |
| `\boxed{\text{X}…}` rewritten to `\boxed{\mathrm{X}}…}` | Leaves an extra `}` (e.g. Summation "Number of strings") | Rewrite removed; `\boxed{\text{…}}` is valid KaTeX. |
| `\s*<!-- markdownlint-disable-line MD024 -->\s*` | Joined headings to the next line (`### Formula$$`) | Only horizontal whitespace is stripped now. |
| `\|` inside `$…$` in GFM table rows | Splits table cells, causing Acorn errors | Inside math in table rows, `\|` is replaced with `\vert ` (renders identically). |

Because of these fixes, **25 source-managed lessons** now plan `UPDATE (state_alignment)`. They are part of the consolidated plan and are compile-checked.

## 12. Summation reconciliation (complete)

Changes to the Linefolders source (backup `linefolders-backup-20261213T124047Z`):
- The inline `srcdoc` quiz was not valid MDX. It is now `<iframe data-qm-embed src="summation_quantum_quiz.html">`, which converts to the same `LessonEmbed` URL the site already uses.
- Study step 4 now includes the website's "optional combined page" link.
- The Cursor/VS Code preview tip was removed, matching the site.

A whitespace-insensitive diff against the published page leaves only two changes:
1. The published `\boxed{\mathrm{Number of strings}}=2^n}` is malformed. It becomes the correct `\boxed{\text{Number of strings}=2^n}`.
2. The quiz `minHeight` changes from 900 to 680, the converter default for quizzes.

No other educational difference remains.

## 13. Remaining protected lessons (6)

| Lesson | Class | Why it stays protected |
|---|---|---|
| supplementary/why-quantum-computing | partial_source | The Linefolders note belongs to the Old-Notes series and uses relative `.md` navigation. The website edition is adapted from it, so adopting would replace the site's links with dead `.md` links. |
| supplementary/chaining-x-and-h-gates | partial_source | Same reason. Also, the converter does not rewrite `../assets/images/` paths, so images would break. |
| supplementary/gate-geometry-on-the-unit-circle | website_managed | No Linefolders source; the content lives in the site repository. |
| supplementary/using-interactive-lessons | website_managed | Same as above. |
| supplementary/archival-lecture-sources | website_managed | Same as above. |
| supplementary/qc-foundations-part-b-deutsch-intro | transcript_reference_only | Linefolders holds the 68 KB transcript; the site page is a curated summary of it. |

All published content for these lessons is preserved: in the site repository, and also in Linefolders wherever a source exists.

## 14. Historical files (29/29 decided)

Decisions are recorded in `remaining-29-historical-file-decisions.json` under `final_preservation_decision`.
- **15 files already in Linefolders.** All visible text and lines were re-verified; the only differences are path references and embed patches. Decision: `archive_only`.
- **13 Old-Notes `<topic>/notes.md` files.** Every non-empty line appears verbatim in the flattened `MyNotes/MarkdownNotes/<topic>.md`, and the referenced images are present. Decision: `archive_only`. The previous run had marked these "skipped" because of the path flattening.
- **1 file, `04-Shared-Resources/embed/README.txt`.** Its text was appended verbatim to the Linefolders `embed/README.md` under "Legacy Obsidian host (historical)" (backup `linefolders-backup-20261213T124313Z`). Decision: `preserved_in_linefolders`.

**Unresolved historical items: none.**

## 15. Consolidated adoption plan

- **Generator:** `scripts/audit/generate_final_adoption_plan.py`
- **Resolutions:**
  - Review copy: `docs/audit/proposed-final-adoption-resolutions.json`
  - Activation file: `docs/audit/sync_resolutions.final-preview.json`
  - **96** rows: the 80 existing rows kept verbatim, plus 16 new `adopt_source` rows bound to the current source and destination hashes.
- **Lesson IDs and URLs:** all 64 unchanged (the content map was not touched).

| Metric | Value |
|---|---:|
| Plan fingerprint | `246a8687bb4db3c4972a35ab7cf7afdb7a4dfde85e27e66f68582b1b0cc199ab` |
| UPDATE `initial_adopt_source` | **16** |
| UPDATE `state_alignment` (converter fixes) | **25** |
| SKIP_UNCHANGED | 17 |
| PROTECTED | 6 |
| Blocking | **0** |
| publication_ready | true |

A CLI dry-run against the activation file produced the same fingerprint.

### MDX compilation (real compiler)

All **41/41** proposed MDX files compile with **0 syntax errors**. KaTeX errors drop from 669 on the current site to **5, in 4 lessons that are already source-managed**. All 5 already existed at HEAD and come from how the sources were written, not from the converter:
- products: `$…$` nested inside `\text{}` (2 errors)
- core-algorithms-part-c-qft-practice: `&` used outside `aligned`
- core-algorithms-part-c-qft: stray `$`
- core-algorithms-part-f: `\end{aligned}` parse error

These render as inline KaTeX errors and do not block the build. They can be fixed later in Linefolders as ordinary source edits.

### Verification after these changes

| Check | Result |
|---|---|
| Guarded suite | **134/134** |
| `sync:validate` | OK |
| `build` | OK |
| `test:browser` | 4/4 |

## 16. CMD — activation and final apply (not executed)

```cmd
cd /d C:\Personal\QuantumMechanics\QuantumMechanics-Learning

REM 1) Activate resolutions (backup first)
copy /Y scripts\content_sync\sync_resolutions.json docs\audit\sync_resolutions.pre-final-backup.json
copy /Y docs\audit\sync_resolutions.final-preview.json scripts\content_sync\sync_resolutions.json

REM 2) Review and save the plan (expect 41 update / 17 skip / 6 protected / 0 blocking, fingerprint 246a8687...)
py -3 scripts\sync-content.py --all --dry-run --save-plan C:\Temp\qm-final-adoption-plan.json

REM 3) Apply the approved plan
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
py -3 scripts\sync-content.py --all --apply --approved-plan C:\Temp\qm-final-adoption-plan.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=

REM 4) Verify
npm run sync:learning
npm run sync:validate
npm run build
npm run test:browser
node scripts\audit\compile_mdx_check.mjs src\content\docs
py -3 scripts\content_sync\tests\run_guarded_suite.py
```

After the apply, `sync:learning` should report **NO CHANGES TO APPLY**. The compile check should list only the 5 pre-existing KaTeX errors from the sources.

To roll back before the apply: `copy /Y docs\audit\sync_resolutions.pre-final-backup.json scripts\content_sync\sync_resolutions.json`.

## 17. Obsidian retirement

Retiring Obsidian becomes **safe once** the apply succeeds and the step 4 checks pass:
- All 29 historical files have a decision; none are unresolved.
- The verified backup (768 files) is kept.
- 58 lessons will be `source_managed` from Linefolders.
- The 6 protected lessons do not depend on Obsidian.

Keep the Obsidian backup; do not delete it. Nothing in this phase deleted files, connected to Supabase, committed, pushed or deployed.