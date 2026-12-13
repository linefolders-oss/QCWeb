# Lesson reconciliation report

Generated with `scripts/audit/generate_reconciliation_reports.py`.

## Divergent protected lessons (49)

| `diff_reason` | Count | Recommended ownership |
|---------------|------:|------------------------|
| `body_difference` | 33 | **source_reconciliation_required** |
| `frontmatter_and_imports` | 10 | **safe_source_managed_baseline_adoption** |
| `frontmatter_only` | 6 | **safe_source_managed_baseline_adoption** |

Other trackable lessons (not divergent): 9 incomplete source, 4 website_primary, etc. — see `lesson-ownership.json`.

## Task 3 — Frontmatter / import cases (16)

Converted Linefolders Markdown **matches** published MDX body. Differences are Starlight frontmatter, `import LessonEmbed`, or similar site-only framing.

**Safe approach:** `adopt_source` resolution bound to current `source_sha256` + `destination_sha256`. Apply uses `mdx_compose.preserve_frontmatter_replace_body` so **future Linefolders edits** update body without stripping imports/components.

### Lesson IDs (`frontmatter_only` + `frontmatter_and_imports`)

**frontmatter_only (6):**

- `basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations`
- `basic-mathematics/essence-linear-algebra/07-inverse-matrices-column-space-and-null-space`
- `basic-mathematics/essence-linear-algebra/10-cross-products`
- `basic-mathematics/essence-linear-algebra/11-cross-products-in-the-light-of-linear-transformations`
- `basic-mathematics/essence-linear-algebra/16-abstract-vector-spaces`
- `quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a-quick-revision`

**frontmatter_and_imports (10):** Essence chapters 02–04, 06, 08–09, 12–15 (see `proposed-lesson-resolutions.json` entries with `proposed_decision: adopt_source` and notes mentioning frontmatter/imports).

## Task 3 — Body difference cases (33)

For each lesson:

- Compared Linefolders source → converted body vs published MDX body (same pipeline as incremental sync).
- Optional Obsidian historical note in `obsidian-historical.md` when a plausible vault path was found.
- **Do not** auto-adopt; staging in `docs/audit/staging-merges/<lesson>/`.

Files per folder:

| File | Purpose |
|------|---------|
| `linefolders-source.md` | Authoring source snapshot |
| `published-mdx.md` | Current website |
| `obsidian-historical.md` | Vault reference (if found) |
| `proposed-merge.md` | LF text + reconciliation comment block (not auto-merged) |
| `REVIEW-NOTES.txt` | Human steps |

Genuinely missing educational information must be judged in review — conversions flag `educational_content_delta: website_or_conversion_delta` when bodies differ.

## Task 4 — Proposed resolutions (not activated)

`docs/audit/proposed-lesson-resolutions.json`:

- **`adopt_source`** proposals for 16 frontmatter/import-aligned lessons (hash-bound).
- **`defer`** proposals for 33 body-difference lessons until staging review completes.

These are **not** written to `scripts/content_sync/sync_resolutions.json`.

## Task 5 — Recommended pilot lesson

| Field | Value |
|-------|--------|
| **Lesson ID** | `basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations` |
| **Linefolders source** | `BasicMaths/Essence of linear algebra/05-Three-Dimensional Linear Transformations/notes/lecture-notes.md` |
| **Published MDX** | `src/content/docs/basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations.mdx` |
| **Difference** | `frontmatter_only` |
| **Ownership** | `safe_source_managed_baseline_adoption` |
| **Assets** | Essence chapter public assets under `public/basic-mathematics/essence-linear-algebra/` (unchanged for pilot) |

### Commands (same scope for plan + apply)

**Baseline (state only, once, after you review ownership reports):**

```cmd
npm run sync:content -- --init-baseline --dry-run
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
npm run sync:content -- --init-baseline --apply
set QM_SYNC_ALLOW_PRODUCTION_APPLY=
```

**Pilot content update (after baseline):**

```cmd
npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --dry-run --save-plan C:\Temp\qm-pilot-plan.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --apply --approved-plan C:\Temp\qm-pilot-plan.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=
```

**Alternates:** chapters 07, 10, 11, 16 (Essence); `core-algorithms-wrap-up-part-a-quick-revision` (QM).

## Related artifacts

- `docs/audit/lesson-ownership.json` — SHA-256 fingerprints
- `docs/audit/proposed-lesson-resolutions.json` — pilot + resolution proposals