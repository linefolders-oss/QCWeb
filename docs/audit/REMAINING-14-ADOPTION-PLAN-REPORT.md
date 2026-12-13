# Remaining 14 Lessons — Batch Adoption Review

**Generated:** 2026-12-13  
**Status:** Resolutions activated (14 pending) + approved plan v2 saved. **No production apply, no sync state/MDX/public/Linefolders changes.**

## Executive summary

| Check | Result |
|-------|--------|
| Candidates revalidated (excl. Ch.03, Ch.05) | **14 eligible**, Ch.03 excluded (`already_source_managed`) |
| Live hash binding vs validation | **All 14 match** at merge time |
| Educational body equivalence | **All true** (`frontmatter_only` / `frontmatter_and_imports`) |
| Asset educational risk (HTML diff analysis) | **0 blocking** (`remaining-14-asset-analysis.json`) |
| `sync_resolutions.json` | **16 entries** (Ch.05 + Ch.03 preserved, **14 new**) |
| Batch dry-run lesson ops | **create 0 · update 14 · skip_unchanged 2 · protected 48 · conflict 0** |
| All UPDATE reasons | **`initial_adopt_source`** (14/14) |
| `publication_ready` / blocking | **True / 0** |
| Approved plan path | `C:\Temp\qm-remaining-14-adoption-plan.json` |
| Plan fingerprint (v2, stable across repeat dry-run) | `420f8a381c7d126b0c8eeec7f7a94ae8e5d0bae7ff8d9a62565942b90c959623` |
| Repeat dry-run fingerprint | **Identical** (verified vs `qm-remaining-14-adoption-plan-verify.json`) |

**Apply scope:** The executor only runs **14** `UPDATE` operations (Ch.03 and Ch.05 remain `skip_unchanged`). Protected lessons are not applied. The approved-plan `executable_assets` array includes manifest rows for the full `--all` scope (fingerprint v2); **file writes on apply are limited to assets owned by the 14 adopting lessons** — see `remaining-14-plan-asset-ops.json` (**29** asset CREATE/UPDATE rows).

**Expected ownership after apply:** **16** `source_managed` (Ch.03, Ch.05, +14), **48** `divergent_protected` / other protected (unchanged).

---

## 1. Fourteen lesson candidates

| # | Lesson ID | Title (published MDX) | Classification | LessonEmbed | Hash OK |
|---|-----------|----------------------|----------------|-------------|---------|
| 1 | `…/02-linear-combinations-span-and-basis-vectors` | 02 — Linear Combinations, Span, and Basis Vectors | frontmatter_and_imports | 3 | yes |
| 2 | `…/04-matrix-multiplication-as-composition` | 04 — Matrix Multiplication as Composition | frontmatter_and_imports | 4 | yes |
| 3 | `…/06-the-determinant` | Lecture 06 — The Determinant | frontmatter_and_imports | 7 | yes |
| 4 | `…/07-inverse-matrices-column-space-and-null-space` | Lecture 07 — Inverse Matrices… | frontmatter_only | 0 | yes |
| 5 | `…/08-nonsquare-matrices-as-transformations-between-dimensions` | 08 — Nonsquare Matrices… | frontmatter_and_imports | 2 | yes |
| 6 | `…/09-dot-products-and-duality` | Lecture 09 — Dot Products and Duality | frontmatter_and_imports | 3 | yes |
| 7 | `…/10-cross-products` | Lecture 10 — Cross Products | frontmatter_and_imports | 3 | yes |
| 8 | `…/11-cross-products-in-the-light-of-linear-transformations` | Lecture 11 — Cross Products… | frontmatter_and_imports | 3 | yes |
| 9 | `…/12-cramers-rule-explained-geometrically` | Chapter 12 — Cramer's Rule… | frontmatter_and_imports | 3 | yes |
| 10 | `…/13-change-of-basis` | Lecture 13 — Change of Basis | frontmatter_and_imports | 3 | yes |
| 11 | `…/14-eigenvectors-and-eigenvalues` | Lecture 14 — Eigenvectors and Eigenvalues | frontmatter_and_imports | 4 | yes |
| 12 | `…/15-a-quick-trick-for-computing-eigenvalues` | 15 — A Quick Trick… | frontmatter_and_imports | 3 | yes |
| 13 | `…/16-abstract-vector-spaces` | Lecture 16 — Abstract Vector Spaces | frontmatter_and_imports | 3 | yes |
| 14 | `quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a-quick-revision` | Core Algorithms Wrap-up Part A — quick revision | frontmatter_and_imports | 0 | yes |

Full dual hashes: `docs/audit/adoption-candidate-validation.json` (regenerated `2026-12-13T09:33:48Z`).

**Excluded from batch:** `…/03-linear-transformations-and-matrices` — already `source_managed` (post-production adoption).

**Not in batch:** 33+ body-difference / deferred lessons remain without `adopt_source` resolutions.

---

## 2. Expected MDX changes (all 14)

For each adopting lesson:

- **Frontmatter** (title, description, sidebar order): **preserved** via `preserve_frontmatter_replace_body`.
- **Imports** (`LessonEmbed` where present today): **preserved**.
- **Body:** synced from Linefolders; **normalized educational content already matches** published body.
- **LessonEmbed `src` URLs** in MDX: **unchanged** (absolute paths already on site).
- **Lesson URLs / IDs:** unchanged (same `destination_mdx` slugs).

Lessons with **no** LessonEmbed today (Ch.07, QM wrap-up): adopt adds no embed imports.

---

## 3. Asset operations on apply (14 lessons only)

Summary for adopting lessons (`remaining-14-plan-asset-ops.json`):

| Lesson | HTML UPDATE | HTML CREATE | Image CREATE | Notes |
|--------|------------|-------------|--------------|-------|
| Ch.02 | 0 | 0 | 0 | all assets identical |
| Ch.04 | **4** | 0 | 0 | prepared_difference (see §4) |
| Ch.06 | 0 | 2 | 1 | extras not referenced in MDX |
| Ch.07 | 0 | 2 | 1 | no LessonEmbed; folder sync |
| Ch.08 | 0 | 0 | 0 | all identical |
| Ch.09 | 0 | 2 | 1 | MDX uses `animation-03…` (existing, skip) |
| Ch.10 | 0 | 2 | 1 | |
| Ch.11 | 0 | 2 | 1 | |
| Ch.12 | 0 | 0 | 0 | all identical |
| Ch.13 | 0 | 1 | 1 | |
| Ch.14 | 0 | 3 | 1 | |
| Ch.15 | 0 | 0 | 0 | all identical |
| Ch.16 | 0 | 3 | 1 | |
| QM wrap-up | 0 | 0 | 0 | all identical |

**Totals for adopting lessons:** HTML **4 UPDATE**, HTML **17 CREATE**, Image **9 CREATE**, **0** unrelated lesson file writes.

### CREATE operations — rationale

Creates are **`new_asset`** in Linefolders vs missing files under `public/`. They **add** demonstrations/images from source trees; they do **not** replace URLs referenced by published MDX (referenced paths such as Ch.09 `animation-03-dot-product-projection.html` remain **skip**). No educational divergence detected.

---

## 4. Chapter 04 — four HTML UPDATEs (detailed)

Same pattern as adopted **Ch.03** (see Ch.03 pilot):

| File | Prepared diff ratio | Reasons | Educational risk |
|------|---------------------|---------|------------------|
| `animation-01.html` … `animation-04.html` | ~0.99957 each | `navigation_link_notes_md_vs_lecture_notes_md`; `embed_path_normalization_on_copy` | **false** |

**Verified diff:** footer link only — published `../notes/notes.md` vs Linefolders `../notes/lecture-notes.md`. Interactive SVG/JS content ~**99.95%** identical.

**Navigation impact:**

- **Starlight lesson navigation:** unaffected (MDX routes unchanged).
- **LessonEmbed iframes:** unaffected (`src` paths in MDX unchanged).
- **Inside standalone HTML footer:** after adopt, link matches Linefolders (`lecture-notes.md`); may not resolve in site IA (same as Ch.03 post-adopt). Does not break embed resize or lesson page links.

---

## 5. Resolutions file

**Path:** `scripts/content_sync/sync_resolutions.json`

- **Preserved verbatim (2):** Ch.05 pilot, Ch.03 production adoption entries (hashes and notes unchanged).
- **Added (14):** fresh live `source_sha256` / `destination_sha256` from validation merge script.

**Not added:** any `defer` / body-difference lessons.

Regenerate merge: `py -3 scripts\audit\merge_remaining_14_resolutions.py` (after revalidation).

---

## 6. Approved plan v2

| Field | Value |
|-------|--------|
| File | `C:\Temp\qm-remaining-14-adoption-plan.json` |
| Schema version | **2** |
| `executable_operations` | **14** × `update` |
| Fingerprint | `420f8a381c7d126b0c8eeec7f7a94ae8e5d0bae7ff8d9a62565942b90c959623` |
| Ch.03 / Ch.05 in plan | `skip_unchanged` |

**Fingerprint note:** Includes `executable_assets` for all lessons in `--all` scope; **only assets for the 14 UPDATE lessons are written on apply.** Filtered list: `docs/audit/remaining-14-plan-asset-ops.json`.

**Stability check:**

```text
qm-remaining-14-adoption-plan.json
qm-remaining-14-adoption-plan-verify.json  → same fingerprint
```

---

## 7. Apply command (Windows CMD)

Run only after reviewing this report and the saved plan.

```cmd
cd /d C:\Personal\QuantumMechanics\QuantumMechanics-Learning
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
npm run sync:content -- --all --apply --approved-plan C:\Temp\qm-remaining-14-adoption-plan.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=
```

**Post-apply verify:**

```cmd
npm run sync:content -- --all --dry-run
```

Expect **16** `source_managed`, **48** protected, **status: NO CHANGES TO APPLY** after a repeat dry-run with unchanged Linefolders.

---

## 8. Supporting audit artifacts

| File | Purpose |
|------|---------|
| `adoption-candidate-validation.json` | Fresh 14-candidate validation |
| `remaining-14-asset-analysis.json` | HTML diff classification |
| `remaining-14-plan-asset-ops.json` | Apply-bound asset CREATE/UPDATE list |
| `proposed-remaining-adoption-resolutions.json` | Original proposed hashes (reference) |
| `remaining-batch-plan-preview.json` | Earlier 15-candidate preview (pre–Ch.03 adopt) |

---

## 9. Blockers

**None** for batch adoption under the criteria above.

**Awareness (not blockers):**

1. **Orphan Linefolders HTML** (e.g. Ch.06 `animation-01`/`02`) will be copied to `public/` but are **not** linked from MDX — optional local demos only.
2. **Ch.04/03-style** footer link reversion in HTML footers after adopt — cosmetic inside standalone animation pages only.
3. **Ch.03 resolution `destination_sha256`** in JSON still reflects pre-adopt binding; lesson is `source_managed` and **skips** — no stale apply attempted.

---

## Restrictions observed

No production apply, sync state/registry edits, MDX/public/Linefolders/Obsidian changes, baseline re-init, Supabase, commit, push, merge, or deploy.