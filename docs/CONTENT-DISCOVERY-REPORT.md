# Content discovery report (Phase 4)

Phase 4 adds **read-only automatic discovery** of modules, Essence chapters, lessons, and related assets in the Linefolders workspace. Discovery does **not** publish content, modify `existing_content_map.json`, or bypass `write_guard.py`.

Related docs:

- [CONTENT-SYNCHRONIZATION-ANALYSIS.md](./CONTENT-SYNCHRONIZATION-ANALYSIS.md) (Phase 1)
- [CONTENT-SYNC-WORKFLOW.md](./CONTENT-SYNC-WORKFLOW.md) (Phases 2–4)
- [CONTENT-MIGRATION-PREVIEW-REPORT.md](./CONTENT-MIGRATION-PREVIEW-REPORT.md) (Phase 3)

## Discovery architecture

```
Linefolders source tree
        │
        ▼
  config.py + source_resolver.py  (Phase 2 — paths, roles)
        │
        ├── existing_content_map.json  (authoritative IDs/slugs/destinations)
        │
        ▼
  discovery.py::run_discovery()
        ├── Module scan (ClassNotes/NN …)
        ├── Essence chapter scan (BasicMaths/Essence of linear algebra/NN-…)
        ├── Supplementary scan (MyNotes/, summation/products where applicable)
        ├── New-lesson heuristics + role classification (extends resolver)
        ├── slug_utils.py (proposed slugs for new candidates only)
        └── discovery_overrides.json (optional exceptions)
        │
        ▼
  DiscoveryManifest (discovery_manifest.py)
        │
        ├── scripts/discover-content.py  (CLI, optional --output JSON)
        └── preview-content-migration.py --include-new  (in-memory new previews)
```

**Design principles**

- Reuse Phase 2 resolvers and Markdown role rules; do not duplicate conversion engines.
- **64 mapped lessons** come from the map first; discovery scans only produce **additional** manifest rows (new candidates, excluded scans, etc.).
- Existing published slugs and lesson IDs are never regenerated for mapped entries.
- Collisions are reported; numeric suffixes are not applied automatically.

## Package modules (new in Phase 4)

| Module | Role |
|--------|------|
| `discovery.py` | Orchestrates scans, merges map entries, detects new candidates |
| `discovery_manifest.py` | `ModuleDiscoveryInfo`, `ManifestEntry`, `DiscoverySummary`, JSON serialization |
| `discovery_config.py` | Skip dirs, asset dir names, override loader/validation |
| `discovery_overrides.json` | Optional include/exclude/slug/assign_to_lesson exceptions |
| `slug_utils.py` | `module_slug()`, lesson slug helpers, Windows case-insensitive collision keys |
| `discover-content.py` | Read-only CLI |

## Supported source layouts

Discovery handles (and tests cover) patterns A–F from the Phase 4 spec:

| Pattern | Layout |
|---------|--------|
| A | Lesson root `notes.md` + `animations/` / `images/` |
| B | `notes/lecture-notes.md` |
| C | `Lecture_Notes.md`, `Study_Notes.md`, `Quick_Revision.md`, `practice/*.md` |
| D | Module-level `NN Topic.md` standalone files |
| E | Module `Notes/01_….md` multi-file notes |
| F | Mixed nested lesson folders and standalone Markdown in one module |

Scans track **seen source Markdown paths** so overlapping walks do not emit duplicate candidates.

## Module discovery (`ClassNotes/`)

- Any directory whose name starts with a numeric prefix (`01`, `09`, `10`, …) is a module.
- No maximum module number; sorting is numeric by prefix.
- Duplicate numeric prefixes → `global_conflicts` / module warnings (status may be `ambiguous`).
- **Publication readiness** (`ModulePublicationStatus`):

| Status | Meaning |
|--------|---------|
| `publishable` | At least one non-excluded educational Markdown lesson (or map-backed content) |
| `source_material_only` | Only transcripts/PDFs/dev placeholders (Module **09** today) |
| `empty` | No substantive files |
| `ambiguous` | Duplicate module numbers |
| `excluded` / `invalid` | Reserved for override or validation failures |

Module **09** is discovered and reported as **`source_material_only`**; it is **not** publishable and must not be added to the sidebar or Supabase in this phase.

## Essence chapter discovery

- Under `BasicMaths/Essence of linear algebra/`, folders matching `NN-Title` (chapter **01–16** today; **17+** supported without code changes).
- Duplicate chapter numbers are reported.
- Existing chapter URLs remain defined by current MDX paths and the content map.

## Markdown classification

Reuses and extends `source_resolver` roles:

| Role | Typical files |
|------|----------------|
| Primary lesson | `notes.md`, `lecture-notes.md`, `Lecture_Notes.md`, numbered lesson notes |
| Study / quick revision / practice / solutions | Named files and `practice/` subtrees |
| Excluded by default | README, image-mapping, editor config, hidden dirs, `__pycache__`, empty `.md` |
| Transcript / dev | `*Transcript*`, ChatGPT exports, development docs |
| Unknown | Counted as ambiguous or excluded; not auto-published |

## Existing mapping precedence

`scripts/content_sync/existing_content_map.json` is unchanged and authoritative:

1. Map entries become manifest rows with `discovery_status` derived from `mapping_status`.
2. Special statuses preserved: `website_primary`, `linefolders_empty_source`, `linefolders_partial`, `transcript_reference_only`.
3. Website-primary lessons are never flipped to source-managed automatically.
4. `baseline_classification` on each mapped entry summarizes source-management eligibility (`equivalent`, `divergent`, `empty`, `partial`, `website_managed`, etc.).

## New slug generation

Only for **`new_candidate`** entries:

- Module: `module-09-quantum-search-estimation` style from folder title.
- Lesson: `grovers-algorithm` from lesson folder or primary file stem.
- Destinations follow existing conventions:
  - MDX: `src/content/docs/quantum-mechanics/<module-slug>/<lesson-slug>.mdx`
  - Assets: `public/quantum-mechanics/<module-slug>/<lesson-slug>/`

Collision detection includes exact slug clashes, destination path clashes, and **case-insensitive** filename clashes on Windows.

## Discovery manifest structure

Top-level JSON (`DiscoveryManifest.to_dict()`):

- `version`, `source_root_relative`
- `modules[]`, `chapters[]`
- `entries[]` — each `ManifestEntry` with area, module/chapter metadata, role, source paths, lesson ID, slug, destinations, conversion profile, `discovery_status`, `source_completeness`, asset dirs, warnings, conflicts, `baseline_classification`
- `summary` — aggregate counts
- `global_conflicts` — module/chapter/slug-level issues

Manifest is **deterministic** (sorted by slug and source path). No sync hashes (Phase 6).

## Overrides

Optional `scripts/content_sync/discovery_overrides.json`:

```json
{
  "exclude_paths": [],
  "include_paths": [],
  "slug_overrides": {},
  "assign_to_lesson": {}
}
```

Invalid or missing paths are reported by `validate_override_paths`. Overrides cannot change existing published lesson IDs or destination paths for mapped lessons.

## Commands

From project root:

```cmd
python scripts/discover-content.py
python scripts/discover-content.py --module 9
python scripts/discover-content.py --chapter 17
python scripts/discover-content.py --new-only
python scripts/discover-content.py --conflicts-only
python scripts/discover-content.py --json
python scripts/discover-content.py --output discovery-manifest.json
python scripts/discover-content.py --source-root "D:\Alt\QuantumMechanics"
```

Preview with newly discovered candidates (in memory only):

```cmd
python scripts/preview-content-migration.py --module 10 --include-new
python scripts/preview-content-migration.py --all --include-new
```

**Production writes remain disabled** (`QM_MIGRATION_ALLOW_WRITE` must not be set for normal use).

## Linefolders validation results (2025-12-13)

Source: `C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics`

| Metric | Count |
|--------|------:|
| Modules discovered | 9 |
| Publishable modules | 8 |
| Source-material-only modules | 1 (Module **09**) |
| Essence chapters | 16 |
| Manifest entries (mapped + scanned) | 64 trackable mapped rows |
| Existing mapped (non–website-primary) | 61 |
| Website-primary | 3 |
| New lesson candidates | **0** |
| Incomplete source mappings (summary) | 20 |
| Excluded Markdown files (unmapped scan) | 22 |
| Ambiguous candidates | 0 |
| Slug conflicts | 0 |
| Manifest entries with asset directory refs | 50 |
| Unique asset directory paths referenced | 74 |

### Module 09

- **Title:** Quantum Search + Estimation  
- **Status:** `SOURCE_MATERIAL_ONLY`  
- **Action this phase:** Report only; no MDX/public writes, no sidebar/catalog changes.

### Additional Markdown vs new lessons

Phase 1 noted many more `.md` files in Linefolders than published lessons. The unmapped scan classifies most extras as **transcripts**, **source-material subtrees**, **dev/README**, or **duplicate/alternate notes** tied to existing lessons. With conservative rules, **no unmapped file qualified as a new publishable lesson** on the current tree.

**Examples requiring human review (patterns, not new auto-lessons):**

- ChatGPT / lecture transcription exports under lesson folders (excluded as transcript role).
- Empty or stub Markdown placeholders mapped as `linefolders_empty_source` (Module 01 pre-course notes).
- Website-primary supplementary pages (`gate-geometry-on-the-unit-circle`, `using-interactive-lessons`, `archival-lecture-sources`).

**Fixture-validated new content (tests only):** Module `10 Future Module` with `01 Grovers Algorithm/notes/lecture-notes.md` and Essence `17-New Mathematics Topic` produce `new_candidate` rows with proposed slugs in temporary fixtures—not in the real Linefolders tree.

## Preview baseline classifications (`--all`)

Migration preview (existing map only) on the real source:

| Diff class | Count |
|------------|------:|
| `body_difference` | 35 |
| `frontmatter_and_imports` | 10 |
| `frontmatter_only` | 6 |
| `incomplete_source` | 9 |
| `website_primary` | 4 |
| **Total** | **64** |

Interpretation: only **six** lessons have byte-identical bodies with site frontmatter/import differences; **nine** have empty/partial/missing source; **four** are website-managed; the remainder have substantive body divergence or site-only components.

`--include-new` on Module 09 previews **0** entries (no publishable lessons).

## Tests

```cmd
python -m unittest discover -s scripts/content_sync/tests -p "test_*.py" -v
```

| Suite | Result |
|-------|--------|
| Phase 2–3 tests | Preserved (43) |
| Phase 4 `test_discovery.py` | Added (15) |
| **Total** | **58 passed** |

Discovery tests use **temporary fixtures only** (no writes to Linefolders).

## Application regression (unchanged site content)

| Check | Result |
|-------|--------|
| `npm test` | 14 passed |
| `verify-lesson-embed-paths.py` | 198 embeds OK |
| `npm run build` | Success |
| `verify-dist-embed-assets.py` | OK |
| `src/content/docs` / `public/` git diff | **No production content changes** |

## Limitations and deferred work

| Item | Phase |
|------|-------|
| Asset copy/sync and HTML embedding patches | 5 |
| Persistent hashes, incremental sync, conflict resolution | 6 |
| Production migration writes | After guards + validation |
| Watch mode, catalog sync, sidebar auto-update | Later |
| Obsidian vault | Not a dependency; do not reintroduce |

## Beginner example: add a future module (no Python changes)

1. In Linefolders, create a folder under `ClassNotes/`, for example:  
   `ClassNotes/10 Quantum Error Correction/`
2. Add a lesson folder with primary notes, for example:  
   `ClassNotes/10 Quantum Error Correction/01 Stabilizer Codes/notes/lecture-notes.md`
3. Optional: add `animations/` or `images/` next to the lesson folder.
4. From the website repo, run:  
   `python scripts/discover-content.py --module 10`  
   You should see the module as **publishable** and a **new_candidate** row with proposed slug and destinations.
5. Preview conversion (still read-only):  
   `python scripts/preview-content-migration.py --module 10 --include-new`
6. **Do not** expect the live site to update until a later write-enabled phase after assets and conflict handling are in place.

## Write protection

`write_guard.py` remains enforced. Phase 4 output is stdout, optional `--output` manifest JSON, or temporary directories inside tests/previews only.