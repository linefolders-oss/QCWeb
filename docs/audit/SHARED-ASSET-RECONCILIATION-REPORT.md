# Shared asset reconciliation report

**Generated:** 2026-12-13 (implementation + Batch A verification)

## Root cause

The sync **planner** treated manifests as `publication_ready` when HTML references validated, but the **executor** rejected any **shared** or **module_shared** asset write without explicit approval (`animation_01.html` on module-05 gates-circuit-design-part-b).

Lesson-level `adopt_source` resolutions do **not** authorize shared destination overwrites.

## Implementation (focused changes)

| Area | Change |
|------|--------|
| `shared_asset_reconciliation.py` | Hash-bound `reconcile_prepared_asset` checks; scoped unresolved shared issues |
| `sync_conflicts.py` | `prepared_sha256` on resolutions; decision `reconcile_prepared_asset` |
| `sync_planner.py` | Blocking `REQUIRES_REVIEW` for unresolved shared writes on **active** CREATE/UPDATE lessons; `publication_ready=false` |
| `sync_executor.py` | Allow shared overwrite only with valid asset resolution; single write per shared destination per apply |
| `plan_approval.py` | `resolutions_digest` in approved-plan fingerprint |

## Batch A asset analysis (41 HTML)

| Metric | Value |
|--------|------:|
| Unique `PREPARED_DIFFERENCE` HTML | 41 |
| Explicit `reconcile_prepared_asset` (shared/module_shared) | **38** |
| Owned-asset workflow (no separate asset resolution) | **3** |
| Apply-bound manifest rows (per-lesson scans) | 51 |
| Duplicate destination rows | Same HTML counted once per adopting lesson in digest |

**Classifications:** embed preparation (41), navigation links (13 subset). **No educational_risk** flags.

**51 vs 41:** 41 unique destinations; 51 rows come from listing manifest entries per lesson scope (duplicate destinations across lessons). Ten rows are duplicate scans of the same `public/` path.

Machine-readable: `batch-a-html-prealign-analysis.json`, `proposed-batch-a-asset-resolutions.json`

## Verification results

| Check | Result |
|-------|--------|
| Unmodified isolated apply (no asset resolutions) | **Blocked** (executor shared protection) |
| Isolated apply with lesson + **38** asset resolutions, no pre-align | **26/26** `source_managed`, first apply **26** |
| Production dry-run (`--all`, temp resolutions) | UPDATE **26**, skip **16**, protected **22**, blocking **0**, **publication_ready true** |
| Plan fingerprint stability | **New** `b0f65ce5c9fd1dbd2790e1a50b35b2f174397da8502fb7a5150b003849b6bc77` (includes `resolutions_digest`) |
| Guarded regression suite | **127** tests, production inventory unchanged |

### Isolated build

`npm ci` / `npm run build` in `%TEMP%` isolated site failed on Windows (**EPERM** on `node_modules` — junction/antivirus). **Not marked passed.** Use production-tree `npm run build` after apply for authoritative build validation.

### Second full-scope sync after isolated adopt

`--all` replan reported **9** blocking `REQUIRES_REVIEW` rows for **supplementary** shared images (outside Batch A). Batch A lessons were already `source_managed`. For idempotency checks, use the same Batch A scope or confirm `skip_unchanged` for the 26 lessons.

## Regression tests

`content_sync/tests/test_shared_asset_reconciliation.py` (5 cases) + existing guarded suite.

## Remaining blockers for production apply

1. Review and activate `proposed-batch-a-asset-resolutions.json` together with lesson resolutions (not active in `sync_resolutions.json`).
2. Install merged preview: `scripts/content_sync/sync_resolutions.batch-a-merged.json` (42 lesson + 38 asset entries).
3. Run apply with fresh `C:\Temp\qm-batch-a-plan.json` only after sign-off.
4. Validate build on the production repo after apply.