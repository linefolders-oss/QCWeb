# Content migration preview report (Phase 3)

**Date:** 2025-12-13  
**Branch:** `feature/content-synchronization`  
**Source:** `C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics`  
**Scope:** Refactor migration scripts for Linefolders; **no changes** to published `src/content/docs` or `public/`.

## Summary

| Item | Value |
|------|------:|
| Mapped entries in `existing_content_map.json` | **64** (all trackable lessons) |
| Migration scripts refactored for Linefolders | **10** |
| Scripts retired / disabled | **1** (`build-01-vectors-mdx.py`) |
| Python unit tests | **43** pass (26 Phase 2 + 17 Phase 3) |
| `npm test` | **14** pass |
| Embed validation | **198** paths OK |
| Production build | **Pass** |
| Published MDX/public git diff | **None** |

## Refactored scripts

| Script | Change |
|--------|--------|
| `migrate-essence-chapter.py` | `essence_root()`, `notes/lecture-notes.md`, shared HTML patch, `--source-root`, write guard |
| `migrate-basic-mathematics-topic.py` | `Summation_Basics.md`, `Products.md`, area paths |
| `migrate-qm-modules-01-03.py` | `module_dir()`, Linefolders module 01–03 layouts |
| `migrate-qm-module-04.py` | `Study_Notes.md`, `module_dir(4)` |
| `migrate-qm-modules-05-08.py` | `module_dir()`, `resolve_lesson_notes()` |
| `migrate-old-notes-phase7.py` | `MyNotes/MarkdownNotes/assets/images` |
| `migrate-phase8-appendix.py` | Scan `ClassNotes` under Linefolders |
| `reproduce-public-assets.py` | `embed/` via config, write guard |
| `sync-01-vectors-assets.py` | Essence `01-Vectors` via config |
| `build-01-vectors-mdx.py` | **Deprecated** (exit 2) |

**New tooling:** `scripts/preview-content-migration.py`, `scripts/content_sync/existing_content_map.json`, `mapping.py`, `markdown_converter.py`, `qm_converter.py`, `assets.py`, `write_guard.py`, `migration_preview.py`.

## Explicit mapping coverage

- **64 / 64** trackable lessons have map entries.
- **Unresolved slugs:** none (every trackable lesson has a row).
- **Special statuses:**
  - `linefolders_empty_source` — module 01 topic files (0-byte placeholders).
  - `website_primary` — 3 supplementary pages (site-authored).
  - `transcript_reference_only` — `qc-foundations-part-b-deutsch-intro` (reference transcript, not full lesson source).
  - `linefolders_partial` — some supplementary pages derived from MyNotes but edited on site.

Module **09** is listed under `excluded_modules` (`.txt` only; no MDX).

## Preview command (`--all` on real Linefolders)

```cmd
python scripts/preview-content-migration.py --all
```

| Classification | Count | Notes |
|----------------|------:|-------|
| `identical` | **16** | Mostly Essence chapters where body pipeline matches published MDX |
| `body_difference` | **44** | Source vs site diverge (expected for Obsidian-era migrations, study notes, supplements) |
| `website_primary` | **4** | Preview skips conversion (site is canonical) |

**Not failures:** Differences are reported for human review; Phase 3 does not overwrite site content.

### Representative samples

| Target | Result |
|--------|--------|
| `--chapter 1` | `body_difference` (source `lecture-notes.md` vs historical pilot MDX) |
| `--module 1` | 9× `body_difference` (preview placeholder text ≠ full site placeholder copy) |
| `--module 3` | 3× `body_difference` (Linefolders notes ≠ Obsidian-migrated site bodies) |
| `--module 5`–`8` | Predominantly `body_difference` (paths resolved; conversion runs) |

## Why many bodies differ

1. **Site content was migrated from Obsidian**, with manual fixes (e.g. module 03 `InteractivePhaseDemo`, link rewrites).
2. **Linefolders layout differs** (module-root `*Notes.md`, `Study_Notes.md` for module 04, `lecture-notes.md` / `Lecture_Notes.md`).
3. **Module 01** site pages use richer placeholder prose than the minimal preview stub.
4. **Supplementary** pages are partly hand-authored or composite.
5. Preview compares **converted body only** (no frontmatter/import merge, no asset copy).

## Write protection

- All migration entry points call `exit_if_write_blocked()` → **exit 3** in Phase 3.
- `--force` does **not** bypass the guard.
- `QM_MIGRATION_ALLOW_WRITE=1` is documented for post–Phase 3 only (still blocked by `_PHASE3_WRITE_BLOCKED` until sign-off).

## Remaining Obsidian references

| Location | Type |
|----------|------|
| `migrate-old-notes-phase7.py` docstring | Historical path in comment (code uses `MyNotes`) |
| `sync-01-vectors-assets.py` docstring | Comment only |
| `strip_obsolete_embed_instructions.py` | MDX post-processor comment |
| Architecture / review Markdown docs | Documentation only |

**Active runtime Obsidian paths in migration code:** **0**

**Obsidian safe to delete:** **Not yet** — validate preview diffs, enable controlled writes in a later phase, and confirm MyNotes/supplementary parity.

## Shared conversion (extracted)

- `markdown_converter.py` — Essence math pipeline, iframe → `LessonEmbed`, height heuristics.
- `qm_converter.py` — QM sanitize, math, iframes, image rewrites.
- `assets.py` — `copy_and_patch_html` / embed script normalization.

Legacy scripts still embed orchestration; they import shared helpers where noted.

## Phase 4 recommendations

1. Improve preview: merge frontmatter preservation, optional asset dry-run checks.
2. Enable writes behind `QM_MIGRATION_ALLOW_WRITE` after diff triage.
3. Implement discovery for new modules (09+) without hard-coded `MODULES[]`.
4. Incremental sync and hash comparison (Phase 5).
5. Align module 01 preview placeholder with `migrate_module_01` generator for apples-to-apples compare.

## Test commands

```cmd
python -m unittest discover -s scripts/content_sync/tests -p "test_*.py" -v
python scripts/preview-content-migration.py --all
npm test
python scripts/verify-lesson-embed-paths.py
npm run build
python scripts/verify-dist-embed-assets.py
```