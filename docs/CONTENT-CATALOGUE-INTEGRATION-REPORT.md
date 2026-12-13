# Content catalogue integration report (Phase 8)

Phase 8 hardens Supabase catalogue synchronization so **published** website lessons drive the database catalogue, with explicit planning, apply gates, and learning-progress preservation. **No production Supabase operations were performed during this phase.**

## Existing Supabase architecture

| Table | Purpose |
|-------|---------|
| `courses` | UUID PK; unique `slug` (`basic-mathematics`, `quantum-mechanics`, `supplementary`) |
| `lessons` | Text PK = stable Starlight lesson id; FK to `courses`; `status` `active` \| `archived` |
| `lesson_progress` | FK to `lessons` **on delete restrict** — lessons are not hard-deleted in routine sync |

Service-role client: `src/lib/supabase/admin.ts` (scripts/server only). RLS remains unchanged.

Migration reference: `supabase/migrations/20251212210000_learning_progress.sql`.

## Catalogue source of truth

1. Published `src/content/docs/**/*.md(x)` with trackable frontmatter (`learning.trackProgress` not false).  
2. `isTrackableLessonId` / `isLessonIndexPath` exclude module indexes and splash pages.  
3. `courseSlugForLessonId` assigns QM modules to **quantum-mechanics** (not one DB course per module).  
4. `existing_content_map.json` + `registered_content_map.json` inform **content** sync and registration; catalogue rows are **not** created for unpublished Linefolders candidates.

## Local catalogue manifest

`buildCatalogManifest()` in `catalog-manifest.ts`:

- No Supabase credentials  
- Deterministic lesson list order (discovery sort)  
- Duplicate ID / missing course detection via `discover-catalog` issues  
- Index page exclusion count  

## Planning vs execution

`planCatalogSync(admin, discovery)`:

| Operation | Meaning |
|-----------|---------|
| `create_course` | Missing course slug |
| `create_lesson` | Published lesson not in DB |
| `update_metadata` | Title, path, sort order, or course FK differs |
| `unchanged` | No write |
| `archive_candidate` | DB row active but not in published manifest — **report only** unless `--allow-archive` |
| `conflict` / `invalid` | Blocking |

Lessons are loaded with **pagination** (500-row pages). Incomplete reads block `--apply`.

`syncCatalogToDatabase` runs writes only when `apply: true`. Routine apply does **not** auto-archive.

## CLI (`npm run sync:catalog`)

| Command | DB | Writes |
|---------|----|--------|
| default / `--local-only` | No | No |
| `--local-only --json` | No | No |
| `--dry-run` / `--report` | Yes | No |
| `--apply` | Yes | Yes (lessons/courses upsert; archive only with `--allow-archive`) |

Production gate: `QM_CATALOG_ALLOW_PRODUCTION_APPLY=1` **and** `--apply` **and** clean plan. CLI prints `supabase project ref: …` from `PUBLIC_SUPABASE_URL` (no secrets).

**Behaviour change:** prior Phase 8 baseline script always upserted and auto-archived; default is now local-only.

## Identity preservation (actual site)

Compared sorted lesson id lists against `tests/fixtures/baseline-lesson-ids.json`:

- **64** trackable lesson IDs unchanged  
- Course assignments unchanged (`basic-mathematics` 18, `quantum-mechanics` 38, `supplementary` 8)  
- **8** published QM modules in manifest; Module 09 excluded (unpublished source only)  
- `registered_content_map.json`: **0** production entries  

## Registry / state test isolation

- `scripts/content_sync/paths.py` — `QM_CONTENT_REGISTRY_PATH`, `QM_CONTENT_SYNC_STATE_PATH`  
- `test_fixture_isolation.py` — SHA-256 before/after production registry and state; subprocess E2E with env overrides  
- E2E `apply_sync_plan` second pass passes isolated `registry_path` (fixes accidental production registry write)

## Registered lesson reuse (content sync)

`sync_planner.py` loads registered slugs: published + registered + destination on disk → **UPDATE** / **SKIP_UNCHANGED**, not repeat **CREATE**.

## Learning progress

- Updates touch `lessons` metadata columns only; `lesson_progress.lesson_id` FK unchanged.  
- New lessons insert new rows; existing completion rows untouched (verified in plan semantics + mock apply tests).  
- Archived lessons (explicit only) retain historical progress via `status` + restrict FK.

## Database testing

- **Vitest:** mock Supabase client — dry-run writes, archive candidate reporting, unchanged re-apply, production flag, future module/chapter discovery in temp docs tree.  
- **No** isolated real Supabase instance in CI; integration tests are **mocked**, not live project tests.

## Automated test results (this phase)

| Suite | Result |
|-------|--------|
| Python `content_sync/tests` | **84** passed (was 81; +isolation, +registered reuse) |
| Vitest | **25** passed (was 18; +7 catalogue) |
| `npm run build` | Success |
| `verify-lesson-embed-paths.py` | 198 embeds OK |
| `npm run sync:catalog -- --local-only` | 64 trackable, 13 index pages excluded, 0 DB writes |

## Remaining blockers before first real catalogue apply

1. Complete first reviewed **content** publication for any new lessons.  
2. Deploy site; verify routes on Render.  
3. Run `npm run sync:catalog -- --dry-run` against staging or production Supabase project.  
4. Human review plan (especially `archive_candidate` — should stay 0 for normal rollout).  
5. Set `QM_CATALOG_ALLOW_PRODUCTION_APPLY=1` only for the intended apply window.

## Phase 9 (deferred)

- Unified npm commands chaining content + catalogue + validation  
- Watch mode  
- Stale-plan fingerprints / combined deployment guards  
- Optional staging Supabase project automation  

## Confirmations

- Production Supabase was **not** accessed or modified in Phase 8 implementation verification beyond optional local `.env` dry-run (not executed in CI).  
- Educational MDX, `public/`, Linefolders, and production registry/state were not modified by fixtures (regression + isolation tests).