# Content synchronization workflow (Phases 2–10)

This document describes the **authoring source**, centralized configuration, path resolution (Phase 2), Linefolders migration preview / refactored migrators (Phase 3), **automatic content discovery** (Phase 4), **asset synchronization preview** (Phase 5), **incremental synchronization with controlled apply** (Phase 6), **persistent registration + dynamic navigation** (Phase 7), and **safe Supabase catalogue integration** (Phase 8). Linefolders content sync and Supabase catalogue sync are **separate** operations: publication to `src/content/docs` does not automatically write the database.

Default **content** sync behaviour remains dry-run; production apply requires `QM_SYNC_ALLOW_PRODUCTION_APPLY=1`. Default **catalogue** sync is local-only (no database); database writes require `--apply` and `QM_CATALOG_ALLOW_PRODUCTION_APPLY=1`.

See also: [CONTENT-SYNCHRONIZATION-ANALYSIS.md](./CONTENT-SYNCHRONIZATION-ANALYSIS.md) (Phase 1).

## Permanent authoring workspace

Create and update educational material here:

`C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics`

Major areas:

| Area | Relative path | Role |
|------|---------------|------|
| Basic mathematics | `BasicMaths/` | Summation, products, Essence of linear algebra |
| Essence of linear algebra | `BasicMaths/Essence of linear algebra/` | Chapter folders `01-Vectors` … `16-Abstract Vector Spaces` (and future `NN-…`) |
| Summation | `BasicMaths/Summation/` | Topic notes |
| Products | `BasicMaths/Products/` | Topic notes |
| Class notes | `ClassNotes/` | Module folders `01 …` through `09 …` (and future modules) |
| Supplementary | `MyNotes/` | Beginner / supplementary Markdown |
| Shared embed | `embed/` | `qm-embed-child.js`, host script, CSS |

The obsolete Obsidian vault (`MyLearningNotes`) is **not** used by this package. **Do not assume Obsidian can be deleted** until a later phase confirms parity and replaces legacy migration inputs.

## Centralized source configuration

Python package: `scripts/content_sync/`

| Module | Responsibility |
|--------|----------------|
| `config.py` | Source root precedence, content area paths |
| `source_resolver.py` | Module/chapter folders, lesson Markdown classification |

Importing `content_sync` **does not** require the source directory to exist. Callers that need the tree must invoke operations that explicitly check availability (`require_source_root`, resolvers after you verify existence, or the diagnostic command).

### Source root precedence

1. Explicit `source_root` argument (CLI `--source-root` or API parameter)
2. Environment variable `QM_CONTENT_SOURCE_ROOT`
3. Default: `C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics`

Example `.env` (local tooling only — **not** read automatically by this package unless you export the variable):

```env
QM_CONTENT_SOURCE_ROOT=C:/Personal/QuantumMechanics/QuantumMechanics-Linefolders/QuantumMechanics
```

Paths may use forward or backward slashes on Windows. Relative values resolve against the **current working directory** when the configuration is read.

There is **no** runtime or production build dependency on Linefolders. The Astro app does not import this package.

## Supported Markdown layout patterns

Lesson folders may use any of these **canonical** primary note locations (case-insensitive unless noted):

- `notes.md`
- `lecture-notes.md`
- `notes/notes.md`
- `notes/lecture-notes.md`
- `Lecture_Notes.md` (at lesson root)

Additional educational filenames (for example `01 QC Foundations Part A Notes.md`, `03 QC Foundations.md`) are treated as **primary candidates** when they look like lesson notes and are not transcripts.

The resolver **classifies** other files separately:

| Role | Examples |
|------|----------|
| Practice | `practice/practice_questions.md` |
| Solutions | `solutions.md`, `practice/solutions.md` |
| Quick revision | `quick-revision.md`, `Quick_Revision.md` |
| Study notes | `Study_Notes.md` |
| Source transcript | `*Transcript*`, `*Transcription*`, `*ChatGpt*` |
| README / dev docs | `README.md`, `image-mapping.md` |
| Index | `00_Index.md` |

When **more than one** primary candidate exists in the same lesson folder, the resolver reports **ambiguity** and does not pick a winner. A future discovery/sync layer must map or disambiguate.

## Module and chapter resolution

### Modules (`ClassNotes`)

Folders are discovered by a leading numeric prefix (e.g. `01 PreCourseVideos&Notes`, `09 Quantum Search + Estimation`). There is **no** hard-coded maximum module number.

- `resolve_module(n)` returns the matching directory, flags **duplicates** if two folders share the same number, and marks **empty** modules (no regular files under the tree).
- Module **09** resolves successfully; an empty module is not publishable and is not added to the website by this phase.

### Essence chapters

Chapter folders match `NN-Title` (e.g. `01-Vectors`, `17-New Topic`). Folders without a numeric prefix (e.g. `_tools`) are ignored.

- `resolve_chapter(n)` supports any chapter number present on disk.
- Duplicate `NN-…` folder names for the same number are reported as ambiguous.

**Important:** Resolvers return **source paths only**. They do **not** generate website slugs or lesson IDs. Existing URLs and Supabase IDs remain defined by in-repo MDX paths and future explicit source→destination maps.

## Diagnostic command (read-only)

From the project root:

```cmd
python scripts/check-content-source.py
```

Override the source root:

```cmd
python scripts/check-content-source.py --source-root "D:\Alt\QuantumMechanics"
```

Exit codes:

| Code | Meaning |
|------|---------|
| 0 | Source root and all content areas found |
| 1 | Source root directory missing |
| 2 | Source root found but one or more content areas missing |

The command never writes MDX, copies assets, or changes source files.

## Tests

From the project root:

```cmd
python -m unittest discover -s scripts/content_sync/tests -p "test_*.py" -v
python scripts/discover-content.py
python scripts/preview-content-assets.py --all
python scripts/preview-content-migration.py --all
python scripts/sync-content.py --init-baseline --dry-run
python scripts/sync-content.py --dry-run
```

Tests use **temporary directories** only; they do not modify Linefolders.

## Phase 3 — Linefolders migration (implemented)

- **Explicit map:** `scripts/content_sync/existing_content_map.json` (64 trackable lessons; regenerate via `generate_existing_content_map.py`).
- **Shared conversion:** `markdown_converter.py`, `qm_converter.py`, `assets.py`.
- **Preview (safe):** `python scripts/preview-content-migration.py --chapter 1` | `--module 5` | `--all`
- **Production writes blocked** in Phase 3: migrators exit with code 3 unless a future phase lifts `write_guard`.
- **Retired:** `build-01-vectors-mdx.py` (use preview or `migrate-essence-chapter.py` after write enablement).

See [CONTENT-MIGRATION-PREVIEW-REPORT.md](./CONTENT-MIGRATION-PREVIEW-REPORT.md) for Phase 3 preview diff statistics.

Migrators accept `--source-root` and read **ClassNotes**, **BasicMaths**, **MyNotes**, and **embed** from Linefolders.

## Phase 4 — Automatic discovery (implemented, read-only)

Discovery inspects the configured Linefolders tree and builds a **deterministic manifest** of modules, Essence chapters, mapped lessons, and **new lesson candidates**—without modifying the website, the map file, or the source tree.

| Module | Responsibility |
|--------|----------------|
| `discovery.py` | `run_discovery()` — module/chapter/lesson scans + map merge |
| `discovery_manifest.py` | Structured manifest types and JSON |
| `discovery_config.py` | Skip lists, asset dir names, override loading |
| `discovery_overrides.json` | Optional include/exclude/slug/`assign_to_lesson` exceptions |
| `slug_utils.py` | Proposed slugs for **new** content only; collision keys |

### Discovery command

```cmd
python scripts/discover-content.py
python scripts/discover-content.py --module 9
python scripts/discover-content.py --new-only
python scripts/discover-content.py --json
python scripts/discover-content.py --output discovery-manifest.json
python scripts/discover-content.py --source-root "D:\Alt\QuantumMechanics"
```

Without `--output`, nothing is written to disk except console output. Exit code **3** indicates blocking slug/module conflicts.

`existing_content_map.json` remains authoritative for published lesson IDs and URLs. Discovery preserves `website_primary`, `linefolders_empty_source`, `linefolders_partial`, and `transcript_reference_only` statuses.

Module **09** is reported as **source-material-only** until eligible educational Markdown exists; it is **not** published in this phase.

### Preview integration

```cmd
python scripts/preview-content-migration.py --all
python scripts/preview-content-migration.py --module 10 --include-new
```

`--include-new` previews conversion for `new_candidate` manifest rows in memory only. Existing preview behaviour for mapped lessons is unchanged; diff classes now distinguish body, frontmatter/imports, incomplete source, and website-primary content.

Full Linefolders validation numbers and examples: [CONTENT-DISCOVERY-REPORT.md](./CONTENT-DISCOVERY-REPORT.md).

### Adding a future module (no Python edits)

1. Create `ClassNotes/NN Your Module Title/` in Linefolders.
2. Add lesson folders using any supported layout (`notes.md`, `notes/lecture-notes.md`, `Lecture_Notes.md`, module `Notes/…`, etc.).
3. Run `python scripts/discover-content.py --module NN` and optionally `python scripts/preview-content-migration.py --module NN --include-new`.
4. Publication to `src/content/docs` and `public/` waits for Phase 6+ (incremental sync) with writes still gated by `write_guard.py`.

## Phase 5 — Asset synchronization preview (implemented, read-only)

Reusable engine under `scripts/content_sync/`:

| Module | Role |
|--------|------|
| `asset_discovery.py` | Files under lesson asset dirs + HTML dependency closure |
| `asset_manifest.py` | Planned copies, comparison status, embed audit |
| `asset_sync.py` | Build manifest, stage copies, embed audit |
| `asset_validation.py` | LessonEmbed / image reference checks |
| `asset_preview.py` | Orchestration |
| `html_dependencies.py` | Static HTML/CSS/JS reference extraction |
| `staging.py` | Safe staging roots (never production `docs/` or `public/`) |

Existing `assets.copy_and_patch_html()` / `prepare_html_content()` patch interactive HTML for `/embed/qm-embed-child.js` (idempotent). Production `qm-embed-host.js` / `LessonEmbed.astro` height protocol is unchanged.

### Commands

```cmd
python scripts/preview-content-assets.py --all
python scripts/preview-content-assets.py --chapter 1
python scripts/preview-content-assets.py --module 4
python scripts/preview-content-assets.py --module 9
python scripts/preview-content-assets.py --all --json
python scripts/preview-content-assets.py --chapter 1 --stage-output "C:\Temp\QM-Asset-Preview"
python scripts/preview-content-migration.py --all --include-assets
```

| Exit code | Meaning |
|-----------|---------|
| 0 | Preview completed; no blocking conflicts |
| 2 | Destination or global conflicts |
| 4 | Invalid references, embed protocol issues, or not publication-ready |

Without `--stage-output`, assets copy to a **temporary** staging directory (deleted after the run). Production files are never modified.

`existing_content_map.json` **`destination_assets`** paths are authoritative for published lessons. Global `public/embed/*` helpers are **website-managed** when Linefolders and production differ.

See [CONTENT-ASSET-SYNCHRONIZATION-REPORT.md](./CONTENT-ASSET-SYNCHRONIZATION-REPORT.md) for Linefolders validation totals and known reference gaps.

## Phase 6 — Incremental synchronization (implemented)

| Module | Role |
|--------|------|
| `sync_state.py` | Versioned `sync_state.json` |
| `sync_baseline.py` | Classify 64 lessons; `--init-baseline` |
| `sync_planner.py` | SHA-256 plan (read-only) |
| `sync_conflicts.py` | Hash-bound `sync_resolutions.json` |
| `sync_executor.py` | Apply with journal/backups |
| `sync_report.py` | Reference fix report |
| `mdx_compose.py` | Preserve frontmatter on update |

```cmd
python scripts/sync-content.py
python scripts/sync-content.py --init-baseline --apply
python scripts/sync-content.py --all
python scripts/sync-content.py --module 10 --apply
python scripts/sync-content.py --report
```

- Legacy `migrate-*.py` / `QM_MIGRATION_ALLOW_WRITE` **does not** authorize bulk writes.
- Production apply: `QM_SYNC_ALLOW_PRODUCTION_APPLY=1` + reviewed plan.

### Divergent protected → source managed adoption

1. Baseline records `divergent_protected` with source, prepared-body, and published MDX hashes.
2. Human adds hash-bound `adopt_source` in `sync_resolutions.json` and runs reviewed dry-run / apply (`--approved-plan`).
3. Apply sets `classification: source_managed` and `adoption_resolution_digest` in `sync_state.json` (resolution JSON stays as audit trail).
4. Further Linefolders edits plan as normal **`source changed`** updates — no resolution hash maintenance.
5. Repeat sync with unchanged source and destination → **`skip_unchanged`** (no MDX rewrite when composed bytes are identical).

Isolated tests may set `QM_SYNC_RESOLUTIONS_PATH` to a temp file. Details: [audit/PILOT-SYNCHRONIZATION-FIX-REPORT.md](./audit/PILOT-SYNCHRONIZATION-FIX-REPORT.md).
- See [CONTENT-INCREMENTAL-SYNC-REPORT.md](./CONTENT-INCREMENTAL-SYNC-REPORT.md).

## Phase 7 — Registration and dynamic navigation (implemented)

| Artifact | Role |
|----------|------|
| `registered_content_map.json` | New lessons after first successful **apply** (historical map unchanged) |
| `navigation_catalog.json` | Preserved sidebar labels for modules 01–08 |
| `content_registry.py` | Register / rollback with sync executor |
| `build-starlight-sidebar.ts` | Sidebar from **published** `src/content/docs` only |

```cmd
python scripts/sync-content.py --navigation-report
```

After a reviewed `sync-content.py … --apply`, commit `registered_content_map.json` when appropriate. Rebuild the site; new modules appear in the sidebar without editing `astro.config.mjs`.

Details: [CONTENT-NAVIGATION-REGISTRATION-REPORT.md](./CONTENT-NAVIGATION-REGISTRATION-REPORT.md).

Fixture tests must not mutate production registry or state. Override paths with:

- `QM_CONTENT_REGISTRY_PATH` → `registered_content_map.json`
- `QM_CONTENT_SYNC_STATE_PATH` → `sync_state.json`

## Phase 8 — Supabase catalogue (implemented)

Source of truth: **published** `src/content/docs` (trackable lessons only). Linefolders discovery candidates are not catalogue rows until they are published on the website.

| Module | Role |
|--------|------|
| `discover-catalog.ts` | Trackable lessons, course assignment, validation |
| `catalog-manifest.ts` | Deterministic local manifest (no Supabase) |
| `catalog-plan.ts` | Plan vs database (pagination, no writes) |
| `sync-catalog.ts` | Execute plan on apply; no routine auto-archive |
| `catalog-safety.ts` | Production apply gate + project label |
| `scripts/sync-learning-catalog.ts` | CLI |

```cmd
npm run sync:catalog
npm run sync:catalog -- --local-only
npm run sync:catalog -- --local-only --json
npm run sync:catalog -- --dry-run
npm run sync:catalog -- --report
npm run sync:catalog -- --apply
```

| Flag / variable | Meaning |
|-----------------|---------|
| (default) | Same as `--local-only` — report from published docs only |
| `--dry-run` / `--report` | Read database, print plan, **no writes** |
| `--apply` | Upsert courses/lessons per plan |
| `QM_CATALOG_ALLOW_PRODUCTION_APPLY=1` | Required for `--apply` (with valid Supabase env) |
| `--allow-archive` | Optional explicit archive of `archive_candidate` rows |

**Stable identities:** `lessons.id` is the Starlight content slug (see `lesson-id.ts`). All **64** existing trackable IDs are preserved; metadata updates do not delete `lesson_progress` rows.

**Production rollout (safe order):**

1. `sync-content.py` publish (reviewed apply) → commit MDX, assets, registry, state  
2. `npm run build` and deploy the site  
3. Verify new routes on Render  
4. `npm run sync:catalog -- --dry-run`  
5. `QM_CATALOG_ALLOW_PRODUCTION_APPLY=1 npm run sync:catalog -- --apply`  

See [CONTENT-CATALOGUE-INTEGRATION-REPORT.md](./CONTENT-CATALOGUE-INTEGRATION-REPORT.md).

## Phase 9 — Unified npm workflow (implemented)

| npm command | Backend |
|-------------|---------|
| `npm run sync:content` | `scripts/sync-content.py` via `scripts/npm/sync-content.mjs` |
| `npm run sync:learning` | `scripts/sync-learning.py` |
| `npm run sync:validate` | `scripts/sync-validate.py` (`--quick`, `--repo-only`) |
| `npm run sync:catalog` | Phase 8 catalogue CLI |

**Watch (preview-only):** `npm run sync:content -- --watch [--debounce-ms 1000] [--poll-ms 1500]`

**Approved plans:**

```cmd
npm run sync:content -- --dry-run --save-plan C:\Temp\qm-content-plan.json
npm run sync:content -- --apply --approved-plan C:\Temp\qm-content-plan.json

npm run sync:catalog -- --dry-run --save-plan C:\Temp\qm-catalog-plan.json
npm run sync:catalog -- --apply --approved-plan C:\Temp\qm-catalog-plan.json
```

Catalogue archiving requires `--archive-lesson <lesson-id>` per row (not `--allow-archive` alone).

Details: [CONTENT-WORKFLOW-AUTOMATION-REPORT.md](./CONTENT-WORKFLOW-AUTOMATION-REPORT.md).

### Example: new lesson → dashboard without losing progress

1. Author notes in Linefolders under `ClassNotes/10 …/01 …/notes/lecture-notes.md`.  
2. `python scripts/sync-content.py --module 10 --dry-run` then reviewed `--apply` (isolated or production with `QM_SYNC_ALLOW_PRODUCTION_APPLY=1`).  
3. Commit new MDX, `registered_content_map.json`, and navigation-related outputs; deploy.  
4. `npm run sync:catalog -- --local-only` — manifest lists the new slug under course `quantum-mechanics`.  
5. After deploy verification, `npm run sync:catalog -- --dry-run` shows `create_lesson` for that ID only.  
6. Approved `--apply` inserts the row; existing `lesson_progress` rows for the other 64 lessons are untouched. Course completion % may drop until the learner completes the new lesson.

## Phase 10 — Final regression, audits, browser tests

| Artifact | Role |
|----------|------|
| `scripts/audit/preservation_audit.py` | SHA-256 Obsidian vs Linefolders vs site |
| `scripts/audit/lesson_ownership_audit.py` | Per-lesson ownership JSON |
| `scripts/audit/obsidian_backup.py` | Optional archive utility (`--execute` never overwrites) |
| `npm run test:browser` | Playwright LessonEmbed + math (requires `npm run build` first) |
| `docs/CONTENT-SYNC-USER-GUIDE.md` | Beginner daily workflow |
| `docs/CONTENT-SYNC-FINAL-REPORT.md` | Production-readiness assessment |
| `docs/OBSIDIAN-RETIREMENT-REPORT.md` | Retirement decision evidence |

**Production baseline init (state only, user-authorized):**

```cmd
npm run sync:content -- --init-baseline --dry-run
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
npm run sync:content -- --init-baseline --apply
set QM_SYNC_ALLOW_PRODUCTION_APPLY=
```

Do not run `--init-baseline --apply` until lesson ownership and divergent protections are reviewed (`docs/audit/lesson-ownership.json`).

## Known limitations

- 49 divergent protected lessons require per-lesson resolutions before source updates apply
- Preview does not merge existing frontmatter / manual site components
- Many Linefolders sources differ from Obsidian-era published bodies (expected; see preview report)
- Discovery does not list every excluded Markdown path in the manifest JSON—only aggregate counts in `summary.excluded_markdown_files`

## Phase 3 integration points (completed)

Migration scripts now use `content_sync` path helpers. When extending migrations:

| Script | Future use of `content_sync` |
|--------|-------------------------------|
| `migrate-essence-chapter.py` | `get_source_config().area_path(ESSENCE_LINEAR_ALGEBRA)` + `resolve_chapter(n)` + `scan_lesson_markdown(chapter_dir)` instead of `LEGACY_ELA` + fixed `notes/notes.md` |
| `migrate-basic-mathematics-topic.py` | `SUMMATION` / `PRODUCTS` area paths |
| `migrate-qm-modules-01-03.py`, `04`, `05-08` | `resolve_module(n)` + walk lesson children; replace `LEGACY_QC` and Obsidian folder names in `MODULES[]` with discovery or manifest |
| `migrate-old-notes-phase7.py`, `migrate-phase8-appendix.py` | `SUPPLEMENTARY_NOTES` (`MyNotes`) |
| `reproduce-public-assets.py` | `SHARED_EMBED` + orchestrate area paths from config |
| `sync-01-vectors-assets.py` | `resolve_chapter(1)` for asset roots |
| Verify scripts | Unchanged — operate on in-repo `src/content/docs` and `public/` |

Do **not** run legacy migrators with `--force` against Linefolders until conversion logic understands `lecture-notes.md` and ClassNotes layouts.

## Application regression checks (after Python changes)

```cmd
npm test
python scripts/verify-lesson-embed-paths.py
npm run build
python scripts/verify-dist-embed-assets.py
```

These validate that website content and embeds are unchanged by configuration-only work.