# Content synchronization — final report (Phase 10)

## Executive summary

Phases 1–10 deliver a **Linefolders-first**, **incremental**, **protected** synchronization pipeline with unified npm commands, catalogue planning, and Obsidian-independent builds. **Implementation and isolated testing are complete.** **Reviewed production rollout, baseline initialization, and Obsidian retirement are not complete** and are explicitly deferred pending human review.

## Final architecture

| Layer | Responsibility |
|-------|------------------|
| Linefolders | Permanent authoring |
| `content_sync` | Discovery, assets, incremental plan/apply, registry, watch |
| `src/content/docs` + `public/` | Published site |
| `discover-catalog` / `sync:catalog` | Local manifest + optional Supabase plan/apply |
| Render | Host static/server build (no Linefolders at build time) |

## Phase overview

Phases 1–9 documented in respective `docs/CONTENT-*-REPORT.md` files. Phase 10 added: file-level preservation audit, lesson ownership JSON, backup utility, deployment verification hardening, Playwright embed tests, executor recovery tests, and final regression.

## Regression results (this run)

| Check | Result |
|-------|--------|
| Python `content_sync/tests` | **94** passed |
| Vitest | **31** passed |
| Playwright `npm run test:browser` | **3** passed (after production `build`) |
| `npm run build` | Success |
| `verify-lesson-embed-paths.py` | 198 embeds OK |
| `npm run sync:catalog -- --local-only` | 64 trackable lessons |
| `--init-baseline --dry-run` | 64 lessons classified (49 divergent protected) |

## End-to-end scenarios

| Scenario | Status | Evidence |
|----------|--------|----------|
| A–K full matrix | Partial | Prior phases + `test_sync.py` E2E module 10; Phase 10 `test_e2e_phase10.py` (repeat sync, stale plan) |
| L repeated sync | Pass | `test_e2e_phase10.py` |
| Watch preview | Pass | Phase 9 `test_source_watch.py` |

Full scenario A–K matrix in one file is not duplicated here; isolated module-10 fixture coverage remains in `test_sync.py`.

## Browser validation

**Performed** via Playwright against `npm run preview`:

- Module 03 lesson with `LessonEmbed`: iframe height vs content, viewport resize, KaTeX on Essence 01.

## Performance (informal)

| Operation | Approximate |
|-----------|-------------|
| `--init-baseline --dry-run` | ~8s |
| Full content `--all` dry-run | ~2s |
| Playwright suite | ~17s |

## Safety verification

- Production apply: `QM_SYNC_ALLOW_PRODUCTION_APPLY` + `--approved-plan` on production root.
- Catalogue apply: `QM_CATALOG_ALLOW_PRODUCTION_APPLY` + `--approved-plan`; archive requires `--archive-lesson`.
- Watch: preview-only (`source_watch.py`).
- Executor rollback: `test_executor_recovery.py`.
- Legacy migrators: `write_guard` unchanged.

## Registry and identities

- **64** trackable lesson IDs unchanged (`tests/fixtures/baseline-lesson-ids.json`).
- Production `registered_content_map.json`: **0** entries.
- Production baseline **not** initialized.

## Supabase

- Integration tests: **mocked** (Vitest). No live production or new isolated Supabase project in Phase 10.

## Deployment verification

- `catalog-deployment.ts` now rejects indistinguishable 401/403 middleware responses (control probe + body hints).
- Vitest HTTP fixtures + optional `--verify-deployment` on catalogue CLI.

## Historical lesson ownership

See `docs/audit/lesson-ownership.json`: **49** `source_requires_reconciliation`, **3** website_managed, **9** incomplete source, etc. Hash-bound resolutions required per lesson; no bulk auto-adopt.

## Known limitations

- 49 divergent lessons block source-managed updates until reviewed resolutions.
- 244 Obsidian files have no byte-match in Linefolders or site (see preservation manifest).
- First production pilot deferred until an eligible lesson is explicitly chosen.
- Render deploy and Supabase apply documented but not executed.

## Remaining rollout steps

See §Rollout below.

## Production-readiness assessment

| Milestone | Status |
|-----------|--------|
| Implementation complete | **Yes** |
| Isolated testing complete | **Yes** (with scenario matrix partial) |
| Ready for reviewed production rollout | **Pending** human baseline + pilot lesson |
| Production rollout complete | **No** |
| Safe to retire Obsidian | **No** (see OBSIDIAN-RETIREMENT-REPORT.md) |

---

## Controlled production rollout (commands — not executed in Phase 10)

**1. Baseline (state only, after reviewing ownership report):**

```cmd
cd C:\Personal\QuantumMechanics\QuantumMechanics-Learning
npm run sync:content -- --init-baseline --dry-run
REM After review:
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
npm run sync:content -- --init-baseline --apply
set QM_SYNC_ALLOW_PRODUCTION_APPLY=
```

**2. Pilot content (narrow scope — replace module/lesson when chosen):**

```cmd
npm run sync:content -- --module NN --dry-run --save-plan C:\Temp\qm-pilot-plan.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
npm run sync:content -- --apply --approved-plan C:\Temp\qm-pilot-plan.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=
```

**3. Validate and build:** `npm run sync:validate` → `npm run build`

**4. Git commit** MDX, `public/`, registry, state (manual).

**5. Deploy** via existing Render workflow.

**6. Verify routes:** set `QM_DEPLOYMENT_BASE_URL` → `npm run sync:catalog -- --dry-run --verify-deployment --save-plan C:\Temp\qm-catalog.json`

**7. Catalogue apply:**

```cmd
set QM_CATALOG_ALLOW_PRODUCTION_APPLY=1
npm run sync:catalog -- --apply --approved-plan C:\Temp\qm-catalog.json
set QM_CATALOG_ALLOW_PRODUCTION_APPLY=
```

**No eligible real pilot lesson was published in Phase 10.** Defer pilot until a lesson is reconciled or a new lesson is ready for first publication.