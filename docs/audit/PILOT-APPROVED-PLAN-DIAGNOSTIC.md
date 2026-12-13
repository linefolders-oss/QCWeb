# Pilot approved-plan diagnostic report

**Date:** 2026-12-13  
**Pilot lesson:** `basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations`  
**Stale-plan message:** `Stale approved plan: source, destination, state, registry, or planned operations changed since review.`

---

## Executive summary

| Question | Answer |
|----------|--------|
| **Why was the pilot plan rejected?** | **Registry and state digests changed** between saving `C:\Temp\qm-pilot-adoption-plan.json` and apply. The approved plan recorded an **empty** registry (`entries: []`). Production registry then contained the **synthetic test lesson** `quantum-mechanics/module-10-future-module/example-lesson`, and `sync_state.json` gained a 65th lesson record. |
| **Did rejected pilot apply write anything?** | **No.** `sync-content.py` calls `require_approved_plan_for_apply()` **before** `apply_sync_plan()`. Chapter 05 remains `divergent_protected` with `adoption_resolution_digest: null`. |
| **Why did `sync:learning` show 9 modules / 1 registered?** | **Persisted leakage**, not dry-run fiction: untracked `src/content/docs/quantum-mechanics/module-10-future-module/` and `registered_content_map.json` with one entry. `count_published_modules()` counts **9** `module-*` doc directories (modules **01–08** plus **`module-10-future-module`**). This is **not** publishable Linefolders Module 09 (`09 Quantum Search + Estimation` remains source-material-only). |
| **Primary root cause of leakage** | **`test_sync.TestIncrementalSync.test_end_to_end_fixture_module_10`** previously called `apply_sync_plan(plan, project_root=_ROOT, apply=True)` **without** isolated `state_path` / `registry_path`. After production baseline initialization, that applied the **module-10 fixture CREATE** to the **real** website root, registry, and state. |
| **Linefolders contamination** | **None.** No `10 Future Module` / `01 Example Lesson` tree under `QuantumMechanics-Linefolders`. |

Stale-plan protection behaved **correctly**. The defect was **test isolation**, not approval fingerprint logic.

---

## Task 1 — What changed on disk

### Registry (`scripts/content_sync/registered_content_map.json`)

**Committed:** `"entries": []`  
**Current:** 1 entry:

| Field | Value |
|-------|--------|
| **lesson_id / slug** | `quantum-mechanics/module-10-future-module/example-lesson` |
| **source_directory** | `ClassNotes/10 Future Module/01 Example Lesson` |
| **destination_mdx** | `quantum-mechanics/module-10-future-module/example-lesson.mdx` |
| **mapping_status** | `registered` |
| **ownership_classification** | `source_managed` |

### Synchronization state (`scripts/content_sync/sync_state.json`)

- **65** lesson records (64 baseline + synthetic `quantum-mechanics/module-10-future-module/example-lesson` with `classification: registered_new`, `sync_status: published`).
- Pilot Chapter 05: still **`divergent_protected`**, hashes unchanged, **no adoption digest**.

### Educational content (untracked / leaked)

- `src/content/docs/quantum-mechanics/module-10-future-module/example-lesson.mdx`
- `src/content/docs/quantum-mechanics/module-10-future-module/index.mdx`
- `public/quantum-mechanics/module-10-future-module/example-lesson/` (animations, assets, images)
- Repo-root `.sync_backups/` copies of the same fixture

### Journal (`scripts/content_sync/sync_journal.json`)

Overwritten by an isolated fixture apply that still used **production-relative paths** in journal entries (backup paths under `%TEMP%`). Confirms **`apply_sync_plan` ran** for module-10; journal target was production package file (now fixed for non-production `project_root`).

### Adoption resolution (`sync_resolutions.json`)

Pilot `adopt_source` entry **present** — **not modified** by this investigation.

### Git

Leakage appears as **modified** `registered_content_map.json`, `sync_state.json`, `sync_journal.json` and **untracked** module-10 docs/public/`.sync_backups/`. Legitimate implementation edits remain separate.

---

## Task 2 — Approved-plan fingerprint comparison

| Plan | Fingerprint (prefix) | `registry_digest` | `state_digest` (prefix) |
|------|----------------------|-------------------|-------------------------|
| Original `qm-pilot-adoption-plan.json` | `6abfc39c…` | Empty entries (len 64) | `8c0945c8…` |
| Diagnostic 1 & 2 (current) | `0386ddf9…` (identical) | Full registry with module-10 (len 768) | `38e16e54…` |

**Differing fingerprint inputs (original → current):**

- **`registry_digest`** — empty → contains synthetic lesson (dominant change).
- **`state_digest`** — 64-lesson baseline → includes module-10 `registered_new` / `published` record.

**Unchanged for pilot executable op:**

- `executable_operations` for Chapter 05 (same source, destination, prepared SHA-256).
- `converter_fingerprint`, `mapping_fingerprint`, `scope.lesson`, `publication_ready: true` (after lesson-scope asset fix).

**Two consecutive dry-runs today:** diagnostic plan 1 and 2 fingerprints **match** (`0386ddf9…`) — planner is deterministic at fixed production state.

**Fresh pilot plan required after cleanup** (not generated here per restrictions).

---

## Task 3 — Verification flow

| Check | Result |
|-------|--------|
| Dry-run vs apply use same `build_content_plan_snapshot()` | Yes (`sync-content.py` builds once per invocation). |
| Timestamps / elapsed in fingerprint | Excluded (`human_summary` not hashed). |
| Registry ordering | Deterministic (`sorted` slugs in `register_published_lesson`). |
| Apply before approval | **No** — `require_approved_plan_for_apply` at lines 245–256 precedes `apply_sync_plan` at 257+. |
| Scoped lesson plan asset inspection | Fixed in prior work (`lesson=` passed to `run_asset_preview`). |
| Real registry/state change invalidates plan | **Yes** — demonstrated by stale pilot rejection. |

---

## Task 4 — Test isolation fixes (confirmed)

### Responsible test

**`scripts/content_sync/tests/test_sync.py` → `test_end_to_end_fixture_module_10`**

- Builds temporary Linefolders `ClassNotes/10 Future Module/01 Example Lesson`.
- Discovery slug: **`quantum-mechanics/module-10-future-module/example-lesson`**.
- **Historical bug:** `apply_sync_plan(..., project_root=_ROOT, apply=True)` with production `sync_state.json` after baseline init.
- **Repairs applied:**
  - `QM_CONTENT_REGISTRY_PATH` and `QM_CONTENT_SYNC_STATE_PATH` set for entire test.
  - All applies use **`project_root=site`** (temp) only; removed production-root apply and `QM_SYNC_ALLOW_PRODUCTION_APPLY`.
  - Assert `site.resolve() != _ROOT.resolve()`.

### Executor journal isolation

- `resolve_sync_journal_path(project_root=…)` — isolated websites write `project_root/.content-sync/sync_journal.json`, not `scripts/content_sync/sync_journal.json`.
- Optional override: `QM_SYNC_JOURNAL_PATH`.

### Regression harness

| Artifact | Purpose |
|----------|---------|
| `scripts/content_sync/tests/production_inventory.py` | SHA-256 + path inventory |
| `scripts/content_sync/tests/run_guarded_suite.py` | Run 102 tests, fail on inventory drift |
| `scripts/content_sync/tests/test_z_production_guard.py` | Meta-test wrapping runner |
| `test_plan_approval.test_registry_digest_change_rejects_stale_plan` | Registry digest stale rejection |
| `test_fixture_isolation` | Subprocess module-10 + full inventory diff |

**Guarded suite result (post-fix):** `102` tests OK, **zero production inventory drift** (relative to current on-disk state; leakage not amplified).

```cmd
py -3 scripts\content_sync\tests\run_guarded_suite.py
```

---

## Task 5 — Targeted cleanup proposal (do not execute yet)

Goal: restore **64-lesson baseline state**, **empty registry**, remove **synthetic module-10** content only. **Preserve** pilot `sync_resolutions.json` entry and legitimate code/doc uncommitted work.

1. **Registry** — Edit `registered_content_map.json`: remove the single entry for `quantum-mechanics/module-10-future-module/example-lesson`; set `"entries": []`.
2. **State** — Edit `sync_state.json`: delete key `quantum-mechanics/module-10-future-module/example-lesson`; verify **64** lesson keys remain; confirm Chapter 05 unchanged (`divergent_protected`, same SHA-256 fields).
3. **Journal** — Reset `sync_journal.json` to `{ "entries": [] }` or last committed version (fixture paths only today).
4. **Untracked content** — Delete directories only:
   - `src/content/docs/quantum-mechanics/module-10-future-module/`
   - `public/quantum-mechanics/module-10-future-module/`
   - `.sync_backups/` files matching `*module-10-future-module*`
5. **Do not** run `git reset --hard`, `git clean -fd` on the whole repo, or re-init baseline.
6. **After cleanup** — New dry-run/save-plan for Chapter 05; expect `registry_digest` empty (or stable post-cleanup), matching state digest, new fingerprint.
7. **Pilot apply** — Only after reviewing **new** plan JSON; same `--lesson` scope; `QM_SYNC_ALLOW_PRODUCTION_APPLY=1` + `--approved-plan`.

---

## Recommended next production pilot command (after cleanup + new plan)

```cmd
cd C:\Personal\QuantumMechanics\QuantumMechanics-Learning

npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --dry-run --save-plan C:\Temp\qm-pilot-adoption-plan-v2.json

REM Review C:\Temp\qm-pilot-adoption-plan-v2.json (registry_digest must match current empty registry)

set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --apply --approved-plan C:\Temp\qm-pilot-adoption-plan-v2.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=

npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --dry-run
```

---

## Files changed during this diagnostic (engineering only)

- `scripts/content_sync/paths.py` — journal path resolution
- `scripts/content_sync/sync_executor.py` — scoped journal writes
- `scripts/content_sync/tests/test_sync.py` — isolation for module-10 e2e
- `scripts/content_sync/tests/production_inventory.py`, `run_guarded_suite.py`, `test_z_production_guard.py`
- `scripts/content_sync/tests/test_fixture_isolation.py`, `test_plan_approval.py`
- `.gitignore` — `_guard_*.json`
- This report

**Production pilot content, baseline, resolutions, and Chapter 05 MDX were not modified by this task.**

---

## Related artifacts

- `C:\Temp\qm-pilot-adoption-plan.json` — stale (pre-leak registry digest)
- `C:\Temp\qm-pilot-diagnostic-plan-1.json`, `qm-pilot-diagnostic-plan-2.json` — current-state twins
- `scripts/content_sync/tests/_guard_before.json`, `_guard_after.json` — post-fix guarded run (identical drift)
- `docs/audit/PILOT-SYNCHRONIZATION-FIX-REPORT.md` — adoption idempotency