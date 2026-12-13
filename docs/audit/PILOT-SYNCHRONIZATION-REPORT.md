# Pilot synchronization report

**Generated:** 2026-12-13 (human review gate — no production sync actions executed)

**Pilot lesson:** `basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations`

---

## 1. Backup verification status

| Check | Result |
|-------|--------|
| Archive outside Obsidian vault | **Yes** — `C:\Personal\QuantumMechanics\Archive\Obsidian-backup-20261213T074315Z.tar.gz` |
| Archive size | **143,615,352** bytes (matches `docs/audit/obsidian-backup-plan.json`) |
| Archive SHA-256 | **Verified** — `7fe683e7e8b207d7ab058fd8a0f0b8c5d4e3988b6f2a7396d08a73346d27e51b` (recomputed 2026-12-13) |
| Live Obsidian file count | **768** files |
| Test extraction | **Pass** — extracted **768** files under `Obsidian\` to `%TEMP%\qm-obsidian-extract-verify`; sample `MyLearningNotes\00-Home\Home.md` present |
| Coverage vs historical inventory | **768/768** (current live tree matches backup plan estimate; preservation audit indexes **750** extension-filtered content files — see `preservation-decisions.json` → `extension_gap`) |

**Integrity:** Archive is real, checksum-valid, and complete for the current vault file count. Obsidian was not modified during verification.

**If backup were missing**, create a new non-overwriting archive from the repo root:

```cmd
cd C:\Personal\QuantumMechanics\QuantumMechanics-Learning
python scripts\audit\obsidian_backup.py --execute
```

(Dry-run only omits `--execute`; the utility refuses to overwrite an existing archive name.)

---

## 2. Pilot source and destination paths

| Role | Path |
|------|------|
| **Lesson ID / URL slug** | `basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations` |
| **Linefolders Markdown** | `C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics\BasicMaths\Essence of linear algebra\05-Three-Dimensional Linear Transformations\notes\lecture-notes.md` |
| **Historical Obsidian notes** | `C:\Personal\QuantumMechanics\Obsidian\MyLearningNotes\01-Basic-Mathematics\Essence of linear algebra\05-Three-Dimensional Linear Transformations\notes\notes.md` |
| **Published MDX** | `src/content/docs/basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations.mdx` |
| **Public assets** | `public/basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations/` (image + optional HTML under Linefolders `animations/`) |

---

## 3. Actual content differences

Preview pipeline classification: **`frontmatter_only`**.

| Comparison | Result |
|------------|--------|
| Linefolders → converted body vs published MDX body | **Match** (normalized) |
| Obsidian `notes.md` vs Linefolders `lecture-notes.md` | **Match** (normalized) |
| Proposed `source_sha256` / `destination_sha256` vs live files | **Match** (2026-12-13) |
| Starlight frontmatter on published MDX | Present (`title`, `description`, `sidebar.order`); **no** `LessonEmbed` import on this lesson |
| `preserve_frontmatter_replace_body` full-file equality | **Not byte-identical** — one newline between closing `---` and body `#` heading (framing-only; educational body unchanged) |
| HTML demonstrations | **2** HTML files exist under Linefolders `animations/`; **not** referenced in published MDX (image reference only) |
| Images | Published MDX references `…/images/concept-01-3d-y-rotation.png`; file present under `public/…` |

**Conclusion:** Differences are **genuinely limited to site framing** (frontmatter / minor MDX glue). Educational prose and math in the published body align with Linefolders. Obsidian is archival-equivalent to Linefolders for this lesson.

---

## 4. Proposed ownership decision

| Field | Value |
|-------|--------|
| **Ownership** | `safe_source_managed_baseline_adoption` |
| **Baseline class** | `divergent_protected` until hash-bound resolution is activated |
| **Decision** | `adopt_source` (proposed, **not** written to production `sync_resolutions.json`) |

### Exact resolution entry (for human activation after review)

Append to `scripts/content_sync/sync_resolutions.json` under `resolutions` (do **not** activate until baseline is reviewed):

```json
{
  "lesson_id": "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations",
  "decision": "adopt_source",
  "source_sha256": "b16c0dcec0fb7c163930c1207e95d4198e7e991c5186b2912bb80f25a67608a0",
  "destination_sha256": "8ae506f16e5ad3690f824eb31ebeadd131d9c57ce4e5f4b8bbdc3fb02d0c2a85",
  "notes": "Pilot: frontmatter_only — preserve website frontmatter/imports via mdx_compose on apply"
}
```

**Operational note (updated 2026-12-13):** Hash-bound `adopt_source` authorizes the **initial** adoption only. After apply, `sync_state.json` records `source_managed` classification and `adoption_resolution_digest`. **Do not** remove or refresh resolution hashes for routine Linefolders edits — see `docs/audit/PILOT-SYNCHRONIZATION-FIX-REPORT.md`.

---

## 5. Safe source adoption (code review)

| Module | Role in pilot |
|--------|----------------|
| `sync_conflicts.py` | `adopt_source` only when decision and hash checks pass |
| `sync_baseline.py` | Records `divergent_protected` + fingerprints without touching MDX |
| `sync_planner.py` | Blocks updates on `divergent_protected` unless `resolution_allows_adopt`; applies `UPDATE` via `preserve_frontmatter_replace_body` path |
| `mdx_compose.py` | Keeps frontmatter block + `import …` lines; replaces body only |
| `sync_executor.py` | Apply uses `preserve_frontmatter_replace_body` for existing MDX; updates state hashes |

**Educational content:** Linefolders changes propagate through conversion → body replace only; site frontmatter and imports are not stripped by design.

**Production guards:** `QM_SYNC_ALLOW_PRODUCTION_APPLY=1` and `--approved-plan` required on the real repo root (`sync-content.py`).

**Not activated:** Production `sync_resolutions.json` remains empty (`resolutions: []`). Production `sync_state.json` not initialized.

---

## 6. Isolated synchronization test results

**Harness:** `C:\Temp\qm-pilot-isolation-run.py` (temp copy of Linefolders lesson + published MDX/public; patched `load_resolutions` only in-process). **Results:** `C:\Temp\qm-pilot-isolation-results.json`.

| Step | Result |
|------|--------|
| Copy production MDX/assets + temp Linefolders | Pass |
| `--init-baseline` equivalent (`build_baseline_state`) | `divergent_protected` recorded |
| Plan with hash-bound resolution, no LF edit | `update` / `fingerprint invalidation` (isolated state FP alignment) |
| LF edit → plan | `update` (with destination-bound resolution) |
| Apply LF edit | Pass — marker in body; **1** MDX write |
| Frontmatter preserved | Pass |
| Lesson ID / relative MDX path | Unchanged |
| Image asset in `public/` | Present |
| Repeat sync (no further LF edit) | **Fixed** — see `PILOT-SYNCHRONIZATION-FIX-REPORT.md` (`skip_unchanged`, zero writes) |
| Manual MDX edit | **Pass** — `protected` / `divergent_protected` (blocks overwrite) |
| Body contains LF change; unrelated sections intact | Pass |

### Before / after (isolated apply)

- **Before:** Published body without `<!-- QM-PILOT-TEST-MARKER -->`.
- **After:** Same Starlight frontmatter; body includes marker from temp Linefolders edit (+31 bytes body delta).
- **Production:** Unchanged (isolated paths only).

### Stable identity

- **Lesson ID:** unchanged.
- **URL:** `/basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations/` (unchanged on production).

---

## 7. Browser validation

After `npm run build`, Playwright (preview on `127.0.0.1:4321`) against **current production** lesson content:

| Test | Result |
|------|--------|
| Lesson heading + KaTeX visible | **Pass** |
| Concept image `concept-01-3d-y-rotation.png` visible | **Pass** |

(No repository test file retained; run was ephemeral.)

---

## 8. Exact production rollout commands

Use the **same** `--lesson` scope for dry-run/save-plan and apply.

### Windows CMD

```cmd
cd C:\Personal\QuantumMechanics\QuantumMechanics-Learning

REM 1) Preview baseline (state only, no MDX writes)
npm run sync:content -- --init-baseline --dry-run

REM 2) Initialize baseline (after review + typed confirmation if using ContentSync.bat menu)
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
npm run sync:content -- --init-baseline --apply
set QM_SYNC_ALLOW_PRODUCTION_APPLY=

REM 3) Human: append pilot resolution to scripts\content_sync\sync_resolutions.json

REM 4) Preview pilot only — save plan
npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --dry-run --save-plan C:\Temp\qm-pilot-plan.json

REM 5) Review C:\Temp\qm-pilot-plan.json, then apply
set QM_SYNC_ALLOW_PRODUCTION_APPLY=1
npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --apply --approved-plan C:\Temp\qm-pilot-plan.json
set QM_SYNC_ALLOW_PRODUCTION_APPLY=

REM 6) Validate + build
npm run sync:validate
npm run build

REM 7) Incremental check (same --lesson scope)
npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --dry-run
```

### PowerShell

```powershell
Set-Location C:\Personal\QuantumMechanics\QuantumMechanics-Learning

npm run sync:content -- --init-baseline --dry-run

$env:QM_SYNC_ALLOW_PRODUCTION_APPLY = "1"
npm run sync:content -- --init-baseline --apply
Remove-Item Env:QM_SYNC_ALLOW_PRODUCTION_APPLY -ErrorAction SilentlyContinue

# After adding resolution JSON manually:
npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --dry-run --save-plan C:\Temp\qm-pilot-plan.json

$env:QM_SYNC_ALLOW_PRODUCTION_APPLY = "1"
npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --apply --approved-plan C:\Temp\qm-pilot-plan.json
Remove-Item Env:QM_SYNC_ALLOW_PRODUCTION_APPLY -ErrorAction SilentlyContinue

npm run sync:validate
npm run build

npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --dry-run
```

### `ContentSync.bat` menu mapping

| Goal | Menu option |
|------|-------------|
| Preview baseline | **16** — preview synchronization baseline (`--init-baseline --dry-run`) |
| Initialize baseline | **17** — prompts `INIT-BASELINE`, then `--init-baseline --apply` |
| Preview pilot lesson | **7** → choose lesson-by-id path, or **4** for module preview if scoped (prefer **7** with lesson id from submenu where available); saves plan under configured plan storage |
| Apply reviewed pilot plan | **7** — complete dry-run/save, then confirm `PUBLISH` (sets `QM_SYNC_ALLOW_PRODUCTION_APPLY`) |
| Review conflicts | **6** |
| Quick validation | **8** |
| Full build | **11** |

---

## 9. Remaining blockers

1. **Human activation** — baseline apply, resolution JSON, approved plan, and pilot apply are intentionally **not** executed in this preparation run.
2. **Repeat sync idempotency** — addressed in code (2026-12-13); verify in production after pilot apply.
3. **Resolution hash workflow** — dual hash binding gates **initial** adopt only; ongoing edits use `source_managed` state (no manual resolution maintenance).
4. **Optional first apply** — may normalize a single newline between frontmatter and `#` heading; review plan diff before `PUBLISH`.
5. **49 − 16 defer lessons** — body-difference lessons remain `defer` in `proposed-lesson-resolutions.json`.
6. **Obsidian retirement** — backup verified; reconciliation reports still required before vault retirement (unchanged from Phase 10).

---

## 10. Recommendation — remaining 15 low-risk lessons

After this pilot succeeds in production (baseline committed, one lesson synced, `npm run build` + spot-check URL):

1. **Batch the other `adopt_source` proposals** in `docs/audit/proposed-lesson-resolutions.json` (**15** lessons: 16 total minus this pilot):
   - **frontmatter_only (5):** 07, 10, 11, 16, `core-algorithms-wrap-up-part-a-quick-revision`
   - **frontmatter_and_imports (10):** Essence 02–04, 06, 08–09, 12–15
2. Add **one hash-bound resolution per lesson** (same shape as §4).
3. Run **per-lesson** or **per-chapter** `--lesson` / `--chapter` scoped dry-run → save-plan → apply (do not use `--all` until planner repeat-sync behavior is accepted).
4. Re-use **`mdx_compose.preserve_frontmatter_replace_body`** — critical for the 10 lessons with `LessonEmbed` imports.
5. Commit `sync_state.json`, MDX, and `public/` only after human review of each plan.

**Pilot readiness:** Backup and content reconciliation support a **go** for this single lesson pending explicit human approval of baseline + resolution + saved plan. **Not** a go for bulk apply until the repeat-sync blocker is reviewed.

---

## Related artifacts

- `docs/audit/PRESERVATION-RECONCILIATION-REPORT.md`
- `docs/audit/LESSON-RECONCILIATION-REPORT.md`
- `docs/audit/proposed-lesson-resolutions.json`
- `docs/CONTENT-SYNC-FINAL-REPORT.md`
- `C:\Temp\qm-pilot-content-compare.json` (machine output from compare script)
- `C:\Temp\qm-pilot-isolation-results.json` (isolated test log)