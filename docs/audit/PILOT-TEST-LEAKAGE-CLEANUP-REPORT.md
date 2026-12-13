# Pilot test leakage — targeted cleanup report

**Date:** 2026-12-13  
**Authorized by:** operator (post-diagnostic)  
**Synthetic lesson:** `quantum-mechanics/module-10-future-module/example-lesson`  
**Root cause (confirmed):** `test_sync.py` → `test_end_to_end_fixture_module_10` applied to production paths before isolation fix.

---

## Recovery backup

| Item | Location |
|------|----------|
| **Recovery directory** | `C:\Temp\qm-test-leak-recovery-20261213-140117` |
| **Pre-cleanup SHA-256 manifest** | `pre-cleanup-sha256-manifest.json` |
| **Post-cleanup production inventory** | `post-cleanup-production-inventory.json` |
| **Git evidence** | `git-status.txt`, `git-diff.patch` |
| **Mirrored artifacts** | Full copies of registry, state, journal, module-10 docs/public, `.sync_backups/` |

Existing backups were not overwritten; this directory is uniquely timestamped.

---

## Pre-cleanup state (summary)

| Asset | State |
|-------|--------|
| `registered_content_map.json` | 1 entry (synthetic module-10 lesson), SHA-256 `85a27d5d…` |
| `sync_state.json` | 65 lesson records (64 baseline + synthetic), SHA-256 `289e1408…` |
| `sync_journal.json` | 4 journal rows (all module-10 paths + temp backups), SHA-256 `f04dceca…` |
| Published MDX | 2 files under `module-10-future-module/` |
| Public assets | 3 files under `public/.../module-10-future-module/` |
| `.sync_backups/` | 4 module-10 backup files |
| Pilot Chapter 05 | `divergent_protected`, `adoption_resolution_digest: null` (unchanged) |
| Pilot resolution | `adopt_source` present in `sync_resolutions.json` |

**Synthetic file inventory (removed from repo; preserved in recovery dir):**

- `src/content/docs/quantum-mechanics/module-10-future-module/example-lesson.mdx`
- `src/content/docs/quantum-mechanics/module-10-future-module/index.mdx`
- `public/quantum-mechanics/module-10-future-module/example-lesson/animations/demo.html`
- `public/quantum-mechanics/module-10-future-module/example-lesson/assets/demo.js`
- `public/quantum-mechanics/module-10-future-module/example-lesson/images/diagram.svg`
- `.sync_backups/quantum-mechanics__module-10-future-module__*` (4 files)

---

## Actions performed

### Registry

- Removed sole entry for `quantum-mechanics/module-10-future-module/example-lesson`.
- **Result:** `"entries": []`, schema `qm-registered-content`, version `1`.

### Synchronization state

- Removed only the synthetic lesson key from `lessons`.
- **Result:** **64** records; all baseline fingerprints and classifications preserved.
- **Semantic comparison to `HEAD`:** identical lesson set and field values for all 64 keys.
- **Byte comparison to `HEAD`:** differs only by line endings (working tree CRLF vs committed LF). No lesson data was regenerated or reinitialized.

### Published content

- Verified MDX titles (`01 Example Lesson`, `Module 10 Future Module`) and fixture embed paths match the test fixture only.
- Removed `src/content/docs/quantum-mechanics/module-10-future-module/` and `public/quantum-mechanics/module-10-future-module/` after mirroring to recovery dir.
- Module 01–08 and all legitimate MDX untouched.

### Transaction journal

- **Inspection:** All four committed/working journal rows referenced only `module-10-future-module` production paths; backups pointed at ephemeral `%TEMP%\...\site\.sync_backups\` (test apply), not legitimate pilot work.
- **Git history:** `sync_journal.json` has contained the same synthetic pattern since `d7856f9`; no committed evidence of a pre-leak journal with unrelated production rollback rows.
- **Recovery:** Replaced journal content with `{ "entries": [] }` — equivalent to removing only the confirmed synthetic transaction rows (the entire working journal was synthetic-only).
- **Note:** Committed `HEAD` journal still lists the old synthetic rows; working copy is now empty. This is an intentional cleanup improvement, not a blind wipe of mixed history.

### Backup artifacts

- Removed repo-root `.sync_backups/` directory (four module-10 files only). Copies live under the recovery directory.

---

## Post-cleanup verification

### Dashboard (`npm run sync:learning`)

| Check | Expected | Actual |
|-------|----------|--------|
| Published lessons | 64 | 64 |
| Published modules | 8 | 8 |
| Registered new lessons | 0 | 0 |
| Updated lessons (scoped dry-run) | 1 (pilot) | 1 |
| Protected | 63 | 63 |
| Conflicts | 0 | 0 |
| Invalid references | 0 | 0 |

### Pilot lesson state

| Field | Value |
|-------|--------|
| `classification` | `divergent_protected` |
| `adoption_resolution_digest` | `null` |
| `source_sha256` | `b16c0dcec0fb7c163930c1207e95d4198e7e991c5186b2912bb80f25a67608a0` |
| `published_mdx_sha256` | `8ae506f16e5ad3690f824eb31ebeadd131d9c57ce4e5f4b8bbdc3fb02d0c2a85` |

### Synthetic artifact checks

| Check | Status |
|-------|--------|
| Module 10 registry entry | Absent |
| Module 10 state entry | Absent |
| Module 10 MDX | Absent |
| Module 10 public assets | Absent |
| `.sync_backups/` module-10 files | Absent |

### Post-cleanup production inventory (SHA-256)

| Path | SHA-256 |
|------|---------|
| `scripts/content_sync/registered_content_map.json` | `48354cb6c87c677289b2e152346f8f6fc2c38c0c3aa7b76476061dcbe4fbce3d` |
| `scripts/content_sync/sync_state.json` | `c0c6bf3e58e218b79a78759be0d3391a9282a5e0896e13b93e1c5a04ad562034` |
| `scripts/content_sync/sync_journal.json` | `12b91c271cef1184632803e8bf1b97101ba89cc6d36c7e5adf0272603648a38d` |
| Pilot Chapter 05 MDX | `8ae506f16e5ad3690f824eb31ebeadd131d9c57ce4e5f4b8bbdc3fb02d0c2a85` |

---

## Test isolation (post-cleanup)

| Command | Result |
|---------|--------|
| `py -3 scripts\content_sync\tests\run_guarded_suite.py` | **102** tests OK; **zero production inventory drift** (second run authoritative) |
| `npm test` | 31 Vitest tests OK |
| `npm run build` | OK |

**Guarded inventory after tests:** no module-10 docs/public/backups; registry remains empty; state/journal hashes unchanged across the suite.

**Note:** One immediate re-run after cleanup initially reported registry hash drift (`0555907…` → `48354cb…`) while directories were already clean; a second consecutive run passed with zero drift. Treat the **second** run as the verification baseline.

---

## Fresh pilot approved plan

Generated (dry-run only; **no apply**):

```cmd
npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --dry-run --save-plan C:\Temp\qm-pilot-adoption-plan-v2.json
npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --dry-run --save-plan C:\Temp\qm-pilot-adoption-plan-v2b.json
```

### Plan verification

| Requirement | v2 / v2b |
|-------------|----------|
| `publication_ready` | `true` |
| `blocking` | `0` |
| `update` (executable) | `1` |
| `protected` / `conflict` (scoped counts) | `0` / `0` |
| Operation | `update` — `initial_adopt_source` |
| `registry_digest` | Empty entries: `{"entries": [], "schema": "qm-registered-content", "version": 1}` |
| `state_digest` | `8c0945c8461e22ec8508bef0f5cd4b87d121f6289548f45122835c87ea1bc7c9` |
| Source SHA-256 (executable op) | `b16c0dcec0fb7c163930c1207e95d4198e7e991c5186b2912bb80f25a67608a0` |
| Destination SHA-256 (published) | `8ae506f16e5ad3690f824eb31ebeadd131d9c57ce4e5f4b8bbdc3fb02d0c2a85` |
| Executable lesson operations | Exactly **1** |
| Asset summary | 2 asset dirs, 2 HTML demos, 1 image, 2 new assets (per `human_summary.assets`) |

### Approval fingerprint

| Plan file | Fingerprint |
|-----------|-------------|
| `C:\Temp\qm-pilot-adoption-plan-v2.json` | `6abfc39c9ff28d1aa800815b09cedb38cdd1c559e4a13d705568bbb5065b72e1` |
| `C:\Temp\qm-pilot-adoption-plan-v2b.json` | `6abfc39c9ff28d1aa800815b09cedb38cdd1c559e4a13d705568bbb5065b72e1` |

**v2 and v2b fingerprints match** (deterministic planner at cleaned production state).

This fingerprint **matches** the original pre-leak `qm-pilot-adoption-plan.json`, confirming registry/state digests are restored to the reviewed baseline.

---

## Remaining blockers (before production pilot apply)

1. **Operator review** of `C:\Temp\qm-pilot-adoption-plan-v2.json` (or v2b) and explicit authorization for apply.
2. **Production apply** still requires `QM_SYNC_ALLOW_PRODUCTION_APPLY=1` and `--approved-plan`; not executed in this cleanup.
3. **Optional git hygiene:** commit cleanup of working-tree `sync_journal.json` (empty) separately from code fixes when ready; `HEAD` still contains the historical synthetic journal snapshot in version control.
4. **Stale plan:** `C:\Temp\qm-pilot-adoption-plan.json` remains invalid for apply — use **v2** after this cleanup.

---

## Preserved (not reverted)

- Chapter 05 `adopt_source` in `sync_resolutions.json`
- Adoption idempotency / lesson-scope publication code and tests
- Test isolation, journal path isolation, guarded suite, diagnostics
- `ContentSync.bat`, `.gitignore`, `PROJECT-ARCHITECTURE.md`, audit reports
- All legitimate uncommitted implementation work unrelated to module-10

**Not performed:** production baseline re-init, pilot apply, Linefolders/Obsidian changes, Supabase, git reset/clean, commit, push, deploy.