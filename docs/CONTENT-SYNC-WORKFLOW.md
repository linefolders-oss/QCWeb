# Content synchronization workflow (Phases 2–4)

This document describes the **authoring source**, centralized configuration, path resolution (Phase 2), Linefolders migration preview / refactored migrators (Phase 3), and **automatic content discovery** (Phase 4). **Incremental sync and production writes are not implemented yet** — published site content is unchanged until a later write-enabled phase.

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
python scripts/preview-content-migration.py --all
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
4. Publication to `src/content/docs` and `public/` waits for Phase 5+ (assets) and Phase 6+ (incremental sync) with writes still gated by `write_guard.py`.

## Known limitations (deferred to later phases)

- No automatic incremental sync or hash-based publication (Phase 6)
- No generalized asset synchronization (Phase 5)
- No watch mode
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