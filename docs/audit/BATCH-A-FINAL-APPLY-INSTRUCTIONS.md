# Batch A final apply instructions (review only — not executed)

## 1. Review artifacts

- `docs/audit/proposed-batch-a-adoption-resolutions.json` (26 lessons)
- `docs/audit/proposed-batch-a-asset-resolutions.json` (38 shared `reconcile_prepared_asset`)
- `docs/audit/SHARED-ASSET-RECONCILIATION-REPORT.md`
- `C:\Temp\qm-batch-a-plan.json` (dry-run preview; regenerate before apply)

## 2. Activate resolutions (after sign-off)

Merge into `scripts/content_sync/sync_resolutions.json`:

- Keep existing **16** lesson `adopt_source` blocks **unchanged**.
- Append **26** Batch A lesson resolutions from `proposed-batch-a-adoption-resolutions.json`.
- Append **38** asset resolutions from `proposed-batch-a-asset-resolutions.json`.

Preview merge file (do not treat as active until you copy):  
`scripts/content_sync/sync_resolutions.batch-a-merged.json`

Expected lesson resolution count: **42**. Asset resolutions are additional rows keyed by `asset_destination`.

## 3. Windows CMD — preview

```cmd
cd /d C:\Personal\QuantumMechanics\QuantumMechanics-Learning
py -3 scripts\audit\batch_a_production_dry_run.py
```

Expect: UPDATE **26**, SKIP_UNCHANGED **16**, PROTECTED **22**, blocking **0**, publication_ready **true**.

Inspect `executable_assets` inside `C:\Temp\qm-batch-a-plan.json`.

## 4. Windows CMD — apply (only after review)

```cmd
cd /d C:\Personal\QuantumMechanics\QuantumMechanics-Learning
npm run sync:content -- --all --dry-run --save-plan C:\Temp\qm-batch-a-plan.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
npm run sync:content -- --all --apply --approved-plan C:\Temp\qm-batch-a-plan.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=
py -3 scripts\content_sync\tests\run_guarded_suite.py
npm run build
npm run sync:content -- --all --dry-run
```

## 5. Post-apply verification

- Dashboard: **42** `source_managed`, **22** protected (Batch B/manual lessons remain).
- Repeat dry-run: **0** executable lesson updates for Batch A slugs.
- Spot-check shared animations (e.g. module-05 `animation_01.html`) and LessonEmbed pages.

## 6. Rollback

Journal + `.sync_backups/` under the site root; restore from journal per `sync_executor` rollback helpers if apply fails mid-batch.