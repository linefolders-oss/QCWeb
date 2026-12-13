# Content asset synchronization report (Phase 5)

Phase 5 implements a **read-only asset preparation and staging engine**. It discovers learning assets from Linefolders, plans copies into safe staging directories, patches HTML for the production embed protocol, compares against existing `public/` files, and validates references in generated MDX previews. **Production `src/content/docs/` and `public/` are not modified.**

Related: [CONTENT-SYNC-WORKFLOW.md](./CONTENT-SYNC-WORKFLOW.md), [CONTENT-DISCOVERY-REPORT.md](./CONTENT-DISCOVERY-REPORT.md).

## Architecture

```
run_discovery() / existing_content_map.json
        │
        ▼
asset_discovery.py  ──► lesson asset trees + HTML dependency closure
        │
        ▼
asset_sync.build_asset_manifest()  ──► compare hashes (source / prepared / production)
        │
        ├── execute_manifest_to_staging()  (temp dir or --stage-output)
        ├── audit_global_embed()  (Linefolders embed/ vs public/embed/)
        └── asset_validation.validate_generated_mdx()
        │
        ▼
preview-content-assets.py  |  preview-content-migration.py --include-assets
```

- **Planning, validation, and execution are separated** so Phase 6 can reuse the same manifest.
- **`destination_assets` in the map** defines public paths for existing lessons (not re-derived from folder names).
- **`prepare_html_content()`** reuses Phase 3 patching; idempotent injection of `/embed/qm-embed-child.js`.

## Supported asset types

Under conventional directories (`animations/`, `images/`, `assets/`, `interactive/`, `practice/`) and local HTML dependency closure:

HTML, images (PNG/JPEG/GIF/SVG/WebP), CSS, JS/MJS, JSON/CSV, fonts, media (MP3/MP4/WebM), WASM.

Excluded: `node_modules`, `.env`, credentials, `.py`, `.txt`, `.pdf`, `.md`, caches, skip-list dirs from discovery config.

## Shared assets

- **Module 04:** multiple lessons map lesson `assets/` files into one shared `public/.../module-04-.../assets/` tree (preserved from the content map).
- Manifest merging detects **duplicate destinations** with different source hashes → `conflict`.
- Identical content referenced from multiple lessons → `shared` / `module_shared` with combined `associated_lesson_ids`.

## Asset manifest entry fields

`source`, `destination` (relative to `public/`), `asset_type`, `processing` (`copy` | `patch_and_copy`), `owner`, `associated_lesson_ids`, `shared`, `status` (comparison), SHA-256 fields, `dependencies`, `warnings`, `conflicts`, `validation_status`.

## HTML patching and height adjustment

- Patched HTML loads **`/embed/qm-embed-child.js`**, which posts `qm-embed-height` to the host (`public/embed/qm-embed-host.js`).
- **`LessonEmbed.astro`** adds `?embed=1` and loads the host script; no changes were made in Phase 5.
- Staged HTML is checked statically (`verify_html_embed_protocol`) for child script presence and patch idempotency.

### Browser validation (limitation)

This repo has **no Playwright/Puppeteer** in CI. Visual resize behaviour was **not** executed in a browser during Phase 5. Confidence relies on:

- Reusing the **unchanged** production host/child protocol.
- Static staging checks on representative patched HTML files.
- Existing site embed verification (`verify-lesson-embed-paths.py`, `verify-dist-embed-assets.py`).

Manual browser checks on `--stage-output` HTML with `?embed=1` are recommended before Phase 6 publication.

## Global embed helpers

| File | Linefolders vs production |
|------|---------------------------|
| `qm-embed-child.js` | Identical |
| `qm-embed.css` | Identical |
| `qm-embed-host.js` | **Differs** — treated as **website-managed**; do not overwrite from Linefolders without review |

## Reference validation

Converted Markdown uses **`destination_assets`** for `public_url_root` (fixes shared package paths). Generated `LessonEmbed` and `/…` image paths are checked against:

1. Planned manifest destinations  
2. Staged copies (when staging enabled)  
3. Existing production `public/` files  

Remaining **invalid reference** causes (full `--all` preview):

- Legacy **workspace absolute paths** still present in some Essence Markdown (10 lessons flagged).
- **21 missing_asset** — references that match neither Linefolders plan nor current production (needs manual review / Phase 6 baseline).

`publication_ready: false` until these are resolved or explicitly baselined.

## Staging safety

`staging.assert_safe_staging_root()` rejects paths inside production `src/content/docs` or `public/`. Staging uses:

```text
<staging>/public/<same layout as site>
```

`write_guard.py` remains enabled; `QM_MIGRATION_ALLOW_WRITE` is not used.

## Commands

```cmd
python scripts/preview-content-assets.py --all
python scripts/preview-content-assets.py --module 4
python scripts/preview-content-assets.py --module 9
python scripts/preview-content-assets.py --all --json
python scripts/preview-content-assets.py --chapter 1 --stage-output C:\Temp\QM-Asset-Preview
python scripts/preview-content-migration.py --all --include-assets
```

Exit codes: `0` OK, `2` conflicts, `4` validation / not publication-ready.

## Linefolders validation (2025-12-13, `--all`)

| Metric | Value |
|--------|------:|
| Lessons inspected | 60 |
| Asset directories | 74 |
| Planned asset files | 559 |
| HTML demonstrations | 226 |
| Images | 333 |
| JavaScript / CSS (discovered) | 0 / 0 |
| Identical to production (hash) | 318 |
| New (no production file) | 37 |
| Prepared or content differences | 204 |
| Shared asset entries | 185 |
| Destination conflicts | 0 |
| Missing HTML dependencies (scan) | 0 |
| HTML embed references (in converted MDX) | 234 |
| Valid / invalid ref checks | 488 / 31 |
| Production files modified | **0** |

**Module 09:** 0 lessons inspected, 0 assets staged (source-material-only module).

**Module 04:** 83 planned assets under shared module `assets/` destination.

### Audit notes

- Many HTML files show `prepared_difference` because production includes embed script patching not present in raw Linefolders sources (expected).
- Some production-only or website-edited assets remain on the site without Linefolders counterparts (`new_assets` / `missing_asset` refs).
- Filename collisions across lessons are tracked per **full destination path**, not by basename alone.

## Tests

```cmd
python -m unittest discover -s scripts/content_sync/tests -p "test_*.py" -v
```

| Suite | Result |
|-------|--------|
| Phases 2–4 | 58 tests (preserved) |
| Phase 5 `test_asset_sync.py` | 13 tests |
| **Total** | **71 passed** |

Application: `npm test` 14 passed; embed validators OK; `npm run build` OK.

## Beginner example (no Python edits)

1. In Linefolders, under a lesson folder, add `images/diagram.png` and `animations/demo.html`.
2. In Markdown, reference `../images/diagram.png` or embed HTML via existing iframe / animation link patterns.
3. Run `python scripts/discover-content.py --module NN` then `python scripts/preview-content-assets.py --module NN`.
4. Optional: `--stage-output` to inspect patched HTML and open `demo.html?embed=1` in a browser with copied `public/embed/` helpers.

Publication to the live site waits for **Phase 6** (hashes, conflict rules, controlled writes).

## Deferred to Phase 6

- Persistent sync hashes and incremental publish
- Automatic conflict resolution vs website edits
- Production writes to `public/` and MDX
- Resolving legacy workspace paths in source Markdown
- Full browser regression suite for iframe resize