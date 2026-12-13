# Content workflow automation report (Phase 9)

Phase 9 adds unified **npm** commands, preview-only **watch mode**, **stale-plan protection**, coordinated **sync:learning** reporting, and **sync:validate** orchestration. No production content apply, Supabase apply, or baseline initialization was performed.

## Unified npm commands

| Command | Role |
|---------|------|
| `npm run sync:content` | Forwards to `scripts/sync-content.py` (default dry-run / `--all`) |
| `npm run sync:learning` | Read-only coordinated status report |
| `npm run sync:validate` | Validation orchestrator (optional `--quick`, `--repo-only`) |
| `npm run sync:catalog` | Unchanged Phase 8 catalogue CLI (default local-only) |

Python is resolved via `py -3`, `python`, or `python3` (`scripts/npm/run-python.mjs`). Exit code **127** if Python is missing.

### sync:content examples (CMD / PowerShell)

```cmd
npm run sync:content
npm run sync:content -- --dry-run
npm run sync:content -- --report
npm run sync:content -- --conflicts-only
npm run sync:content -- --new-only
npm run sync:content -- --module 9
npm run sync:content -- --navigation-report
npm run sync:content -- --watch --debounce-ms 1000
npm run sync:content -- --dry-run --save-plan C:\Temp\qm-plan.json
npm run sync:content -- --apply --approved-plan C:\Temp\qm-plan.json
npm run sync:content -- --init-baseline --dry-run
```

`--apply` on the production website root requires:

1. `QM_SYNC_ALLOW_PRODUCTION_APPLY=1`
2. `--approved-plan` matching a recent `--dry-run --save-plan`

Isolated `--project-root` (tests) may apply without an approved plan.

## Watch mode

Implementation: `scripts/content_sync/source_watch.py` (polling, not Obsidian).

- Watches `BasicMaths/`, `ClassNotes/`, `MyNotes/`, `embed/` under the configured source root.
- Ignores `src/content/docs`, `public`, `.git`, `node_modules`, `dist`, `.astro`, temp/backup files.
- **Preview-only** — calls `build_sync_plan` after debounce; never calls `apply_sync_plan`.
- Options: `--debounce-ms` (default 800), `--poll-ms` (default 1500).
- Debounced batches infer module/chapter scope for a single consolidated plan.
- No overlap: scan queue during active planning.

## Stale-plan protection

**Content:** `scripts/content_sync/plan_approval.py` — fingerprint over scope, source root, state/registry digests, converter/mapping fingerprints, and executable operation hashes.

**Catalogue:** `src/lib/learning/catalog-plan-approval.ts` — manifest fingerprint, operation digest, Supabase project label, deployment confirmation token, explicit archive lesson IDs.

Saved plans must be `.json` outside production `docs/` and `public/`. No secrets stored.

**Catalogue apply** requires `--approved-plan`. **`--allow-archive` alone is rejected**; use `--archive-lesson <id>` per lesson.

## Deployment-aware catalogue

`src/lib/learning/catalog-deployment.ts`:

- Optional `--verify-deployment` with `QM_DEPLOYMENT_BASE_URL` or `QM_DEPLOYMENT_CONFIRMATION`.
- HEAD requests to **lesson paths** (not homepage-only).
- Treats **401/403** as “route exists behind auth”; **404** fails verification.
- Phase 9 tests use a **local HTTP fixture**, not production Render.

## sync:validate

| Mode | Behaviour |
|------|-----------|
| Default full | Embeds, local catalogue, discovery (if source present), content dry-run, Vitest, Python tests, `npm run build`, dist embed check |
| `--quick` | Skips Vitest, Python suite, build, dist check |
| `--repo-only` | Skips Linefolders discovery/content plan |

Never applies content or touches Supabase.

## sync:learning

`scripts/sync-learning.py` → consolidated human report (content changes, assets, publication section). Remote catalogue status reported as **unknown** (no automatic Supabase connection).

## Production authorization (unchanged)

- Content: `QM_SYNC_ALLOW_PRODUCTION_APPLY=1` + `--apply` + approved plan (production root).
- Catalogue: `QM_CATALOG_ALLOW_PRODUCTION_APPLY=1` + `--apply` + `--approved-plan`.
- npm wrappers do not set either variable.

## Phase 8 Supabase reads

Phase 8 implementation did **not** require live Supabase for default/`--local-only` workflows. `--dry-run` / `--report` may read the database when credentials exist in `.env`; Phase 9 did not run those against production during verification.

## Automated test results

| Suite | Count | Notes |
|-------|------:|-------|
| Python `content_sync/tests` | **90** | +plan approval, +watch helpers |
| Vitest | **29** | +npm python resolve, +catalog plan approval, +deployment HTTP mock, +archive guard |
| `npm run build` | Pass | Via full validate when run |
| Embed verify | 198 paths | Unchanged |

### Behaviours covered (not only counts)

- Stale content / catalogue plan rejection
- Production apply requires approved plan
- Archive requires explicit lesson IDs
- Watch ignore rules and module scope inference
- Deployment verification mock (200 vs 404)
- Registry/state isolation (Phase 8 tests retained)

## Performance (informal, isolated fixtures)

| Scenario | Approximate |
|----------|-------------|
| Full content dry-run (`--all`) | ~2s (machine-dependent) |
| Watch poll interval | 1500ms default |
| Debounce | 800ms default |
| Unchanged re-sync | 0 file writes (existing planner) |

## Browser / LessonEmbed resizing

Automated browser resizing validation was **not** run. No change to production embed helpers.

**Manual procedure (Phase 10 candidate):**

1. `npm run dev`
2. Open a lesson with multiple `LessonEmbed` blocks and math.
3. Resize the window; confirm iframe height tracks content without persistent double scrollbars or large blank gaps.
4. Repeat on a quantum-mechanics module page with several HTML demos.

## Daily workflow (minimal)

1. Edit notes in Linefolders.
2. `npm run sync:content -- --watch` (optional) or `npm run sync:content` after saving.
3. `npm run sync:learning` for a one-screen status.
4. When ready: `--dry-run --save-plan`, review JSON, then `--apply --approved-plan` with production flag if targeting this repo.
5. `npm run build`, deploy, verify routes, then catalogue `--dry-run --save-plan` / `--apply --approved-plan` separately.

## Remaining blockers (first real sync)

1. Initialize baseline (`--init-baseline --apply`) when authorized — state only.
2. Resolve or adopt divergent protected lessons per policy.
3. Reviewed content apply + deploy before catalogue apply.
4. Browser embed QA (Phase 10).

## Phase 10 recommendation

- Playwright (or similar) embed resize suite against `npm run dev`.
- Optional `sync:content --watch-apply` behind dual authorization + approved plan refresh.
- Staging Supabase + Render URL in CI for dry-run integration.