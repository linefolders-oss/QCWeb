# Batch A final production readiness

**Generated:** 2026-12-13T11:18:05.318679+00:00

## Executive summary

| Item | Result |
|------|--------|
| Unique PREPARED_DIFFERENCE HTML (production) | **41** |
| Unmodified isolated apply | **FAILED: Refusing to overwrite shared asset without review: quantum-mechanics/module-05-core-algorithms/gates-circuit-design-part-b/animations/animation_01.html** |
| Reviewed isolated reconcile + adopt | **OK** |
| Isolated build | exit **1** (Windows `node_modules` junction EPERM in temp site — adopt/lifecycle validated separately) |
| Production inventory drift | **none** |
| `sync_resolutions.json` merged (42) | **preview only at C:\Personal\QuantumMechanics\QuantumMechanics-Learning\scripts\content_sync\sync_resolutions.batch-a-merged.json** |

## Task 1 — HTML pre-alignment decisions

Full machine-readable: `batch-a-html-prealign-analysis.json`

Shared/module-shared assets with PREPARED_DIFFERENCE cannot be updated during lesson adopt without prior reconciliation (executor protection). Pre-alignment in the prior isolated run made **41** unique destinations IDENTICAL so adopt could continue.

| Classification | Files (approx.) |
|----------------|----------------:|
| embed_preparation | 41 |
| navigation_link_differences | 13 |

## Task 2 — Unmodified production replica

**Verified:** Fresh isolated site + production `public/` + production sync state; **no** destination HTML pre-write before plan/apply.

**Apply error:** `Refusing to overwrite shared asset without review: quantum-mechanics/module-05-core-algorithms/gates-circuit-design-part-b/animations/animation_01.html`

**Per-lesson manifest (misleading):** every Batch A lesson has at least one owned PREPARED_DIFFERENCE HTML; unmodified apply still fails on the **first shared** destination encountered during executor walk: `quantum-mechanics/module-05-core-algorithms/gates-circuit-design-part-b/animations/animation_01.html` (also referenced by other lessons).

## Task 3 — Reviewed isolated reconciliation

After reviewed LF-prepared reconciliation (embed/navigation-only classifications; **0** `educational_risk` flags in `batch-a-html-prealign-analysis.json`), isolated adopt executed **26** ops; second pass **0**; batch source_managed **26/26**.

Isolated `npm run build` failed: broken/unreadable `node_modules` junction under `%TEMP%`. Run `npm run build` on the production tree after apply as the authoritative build check.

## Task 4 — Production plan

Plan written to `C:\Temp\qm-batch-a-plan.json` (dry-run only, **not applied**).

- Fingerprint: `1efc9db33f9e40eb5b2ba7989c490659635a3548104a07d8b86f2d964642f6be`
- Stable repeat dry-run: **True**
- Adopt UPDATE count: **26**
- Apply-bound asset rows (update/create): **51**

Merged resolutions preview: `scripts/content_sync/sync_resolutions.batch-a-merged.json` (**not** installed as production `sync_resolutions.json` until you approve).

## Proposed hash-bound shared asset reconciliation (no bypass)

1. **Document** each shared PREPARED_DIFFERENCE destination in `batch-a-html-prealign-analysis.json` (hashes + classifications).
2. **Approve** a dedicated asset-normalization apply (LF-prepared bytes) for destinations with embed/navigation-only diffs.
3. **Engine gap (reproducible):** `sync_executor` rejects all `shared`/`module_shared` overwrites even when lesson `adopt_source` is hash-bound. Production lesson apply will fail until destinations are IDENTICAL on disk **or** executor gains explicit `asset_destination` resolutions (without weakening conflict detection).
4. **Alternative:** Run approved asset updates lesson-by-lesson for **owned** assets first; shared assets require separate human-approved asset plan.

## Production apply (do not run until blockers cleared)

```cmd
cd /d C:\Personal\QuantumMechanics\QuantumMechanics-Learning
npm run sync:content -- --all --dry-run --save-plan C:\Temp\qm-batch-a-plan.json
REM Inspect executable_assets for shared UPDATE rows
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
npm run sync:content -- --all --apply --approved-plan C:\Temp\qm-batch-a-plan.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=
py -3 scripts\content_sync\tests\run_guarded_suite.py
```

Re-run this audit: `py -3 scripts\audit\batch_a_final_production_readiness.py`

## Remaining blockers

- Shared HTML normalization must be explicitly approved and applied (or destinations pre-matched) before production lesson adopt succeeds.
- Install merged 42 resolutions into `sync_resolutions.json` only after asset strategy sign-off.
