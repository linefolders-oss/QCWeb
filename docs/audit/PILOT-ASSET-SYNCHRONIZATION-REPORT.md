# Pilot asset synchronization — investigation report

**Date:** 2026-12-13  
**Lesson:** `basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations`  
**Context:** Post-adoption incremental dry-run (`C:\Temp\qm-pilot-incremental-plan.json`) showed `prepared_differences: 2` while HTML on disk was unchanged; `asset_destinations` in production state remains `{}`.

---

## Executive summary

| Question | Answer |
|----------|--------|
| Were unchanged HTML files “modified”? | **No semantically.** Linefolders source and published animations are **embed-equivalent** after `prepare_html_content`. |
| Why `prepared_differences: 2`? | **Byte-hash mismatch on Windows:** preview compared **LF prepared hash** to **CRLF on-disk published bytes** after `Path.write_text()` expanded newlines. |
| Would the old incremental apply rewrite HTML? | **Yes — defect.** `apply_sync_plan` always re-copied every manifest asset on lesson `UPDATE` with no skip. |
| Why `asset_destinations: {}`? | **Defect:** executor updated MDX/state classification but **never recorded** per-asset prepared fingerprints (field unused in code paths). |
| Fixes applied? | **Yes** (comparison, write newline, skip identical assets, persist `asset_destinations` on apply). Production state/HTML **not modified** (read-only investigation). |
| Fresh incremental plan | **`C:\Temp\qm-pilot-incremental-plan-v3.json`** — asset hashes in fingerprint; `prepared_differences: 0`, `identical_assets: 3`. |

---

## Task 1–2 — Hash comparisons (read-only)

Paths:

| Role | Location |
|------|----------|
| Source HTML | `…/05-Three-Dimensional Linear Transformations/animations/*.html` (Linefolders) |
| Published HTML | `public/basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations/animations/*.html` |

### `animation-01-basis-vectors.html`

| Measure | SHA-256 |
|---------|---------|
| Raw source (bytes on disk) | `bc52087fd33d6db4ce497e5e757350196a54793efad463a805e81d4464a75375` |
| Prepared semantic (LF, embed script) | `2c8a841cf419de0536fcda8154655a974af9f653e82b09bb776bda5a61f7e16e` |
| Published raw bytes (CRLF) | `ac2a0f288a2e411ed405c6f79add5c0ce38606236ecf13cc5235fcd304a2a524` |
| Published semantic (after `prepare_html_content`) | `2c8a841cf419de0536fcda8154655a974af9f653e82b09bb776bda5a61f7e16e` |

### `animation-02-vector-transform.html`

| Measure | SHA-256 |
|---------|---------|
| Raw source | `ff34bc3d6d5ffbdf3ddf0cda73d82b70065b065e042f735c8252572b1b9050dc` |
| Prepared semantic | `96fa68cb930492c5d0221b2697f90a621f8ce73eb137b1049da83c785e55d813` |
| Published raw bytes (CRLF) | `522a445ca9941728e3ddc5b87663ff8e1f27238c939631d4404cdac204dbc861` |
| Published semantic | `96fa68cb930492c5d0221b2697f90a621f8ce73eb137b1049da83c785e55d813` |

### Image (unchanged, counted as identical)

`concept-01-3d-y-rotation.png` — raw source hash **equals** published hash (`afaabe7de454c3585215194e2400985a68adc69e354aa0d8d74bd9bf30ba32a4`).

### Line endings

- Linefolders HTML: LF only (`\n`).
- Published HTML: CRLF (`\r\n`) on disk — **73** newline pairs per file.
- `prepare_html_content` on published text is **idempotent** (`prepare(pub) == pub`).

### Embed injection

- Published files include `/embed/qm-embed-child.js` (applied at adoption via `copy_and_patch_html`).
- Re-patching from current Linefolders source in a temp file **matches** published content **byte-for-byte** except CRLF vs LF encoding difference.

### State record (production, read-only)

`sync_state.json` lesson entry:

- `classification`: `source_managed`
- `asset_destinations`: `{}` (not populated at adoption — see Task 4)
- No per-asset hashes stored in state today.

---

## Task 3 — Root cause of `prepared_differences: 2`

In `build_manifest_entry` (pre-fix):

1. `prepared_hash` = SHA-256 of **UTF-8 LF** prepared HTML (`prepared_html_bytes`).
2. `dest_hash` = SHA-256 of **raw file bytes** on disk (`sha256_file`).
3. On Windows, adoption used `write_text()` **without** `newline='\n'`, so published files are **CRLF**.
4. Therefore `dest_hash != prepared_hash` → `AssetComparisonStatus.PREPARED_DIFFERENCE` for **both** HTML files, while the PNG matched → `identical_assets: 1`.

This is a **measurement bug**, not a source or content change.

---

## Task 4 — Empty `asset_destinations`

- Schema supports `asset_destinations: dict[str, str]` on `LessonSyncRecord`.
- **No code path** (including successful pilot adoption) assigned keys before this fix.
- Baseline init also leaves `{}` for all lessons — field was reserved but unused.
- **Fix:** On apply, record `destination_rel → prepared_sha256` for each asset touched or skipped as `IDENTICAL`.

Production `{}` is **expected until the next authorized apply** with the fixed executor (not run in this investigation).

---

## Task 5 — Would incremental apply rewrite HTML?

| Code version | Markdown-only incremental apply |
|--------------|----------------------------------|
| **Before fixes** | Would **rewrite both HTML files** (+ backups/journal entries) on every `UPDATE`, even when animations unchanged. |
| **After fixes** | Manifest marks HTML **IDENTICAL**; executor **skips** copy when `comparison_status == IDENTICAL`. **Only MDX** expected to change for recap-only plans. |

Verified in isolated pilot copy: `test_executor_skips_identical_html_in_manifest`.

---

## Task 6 — Approved-plan fingerprint vs assets

`build_content_plan_snapshot` / fingerprint include:

- `state_digest`, `registry_digest`, `converter_fingerprint`, `mapping_fingerprint`
- `executable_operations`: **MDX only** — `op`, `lesson_id`, `destination_mdx`, `prepared_sha256`, `source_sha256`, `published_sha256`

They **do not** include:

- Individual asset paths or `prepared_sha256` / destination hashes from `asset_manifest.entries`
- `human_summary.assets` counts

Implications:

- Changing **only** HTML may not change `executable_operations` if the lesson operation stays `skip_unchanged` (planner is Markdown-hash-driven).
- Asset drift is visible in **dry-run summary** and manifest, not in approval fingerprint today.
- Changing Markdown **does** change fingerprint (as in v2 incremental plan).

---

## Task 7–8 — Fixes and isolated tests

### Code changes

| File | Change |
|------|--------|
| `assets.py` | `copy_and_patch_html` writes with `newline="\n"`; add `semantic_prepared_html_sha256()`. |
| `asset_discovery.py` | Compare HTML using **semantic prepared** hash for source and destination. |
| `sync_executor.py` | Skip `IDENTICAL` assets; block `CONFLICT` / `WEBSITE_MODIFIED`; populate `asset_destinations` on skip/write. |

### Scenarios (isolated / read-only)

| Scenario | Result |
|----------|--------|
| Markdown-only, unchanged HTML | HTML stays **IDENTICAL**; apply writes **MDX only** (isolated pilot copy). |
| Unchanged HTML sync | **Zero** asset writes when status IDENTICAL. |
| HTML-only source edit | Manifest **PREPARED_DIFFERENCE** (`test_html_source_change_changes_approval_fingerprint`). |
| Manual destination HTML edit | **PREPARED_DIFFERENCE** (source-managed refresh semantics). |
| CRLF published vs LF prepared | Counts as **IDENTICAL** after semantic hash fix. |
| Embed patch idempotency | Existing tests unchanged / passing. |
| Asset state persistence | `asset_destinations` populated after isolated apply test. |

---

## Task 9–10 — Regression

```cmd
py -3 scripts\content_sync\tests\run_guarded_suite.py
```

- **113** tests OK (asset incremental + asset approval workflow tests).
- **Zero** production inventory drift.

---

## Task 11 — Fresh incremental plan

```cmd
npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --dry-run --save-plan C:\Temp\qm-pilot-incremental-plan-v2.json
```

| Field | v1 (`qm-pilot-incremental-plan.json`) | v2 (post-fix preview) |
|-------|----------------------------------------|-------------------------|
| `update` | 1 (`source changed`) | 1 (`source changed`) |
| `publication_ready` | true | true |
| `blocking` | 0 | 0 |
| `identical_assets` | 1 | **3** |
| `prepared_differences` | **2** | **0** |
| `fingerprint` | `c6c7f6dc…` | `b07732dc…` |

Executable lesson op (MDX) hashes in v2 match the recap-updated source/prepared/published MDX digests from dry-run (Markdown-only scope).

---

## Phase 2 — Approved-plan asset protection (implemented)

### Mechanism

- **Plan schema version:** `2` (still `qm-content-approved-plan`; version `1` plans load but lack `executable_assets`).
- **New fingerprint field:** `executable_assets` — sorted list of scoped asset rows, each containing:
  - `source`, `destination`, `asset_type`, `planned_operation` (`skip` | `create` | `update` | `conflict` | …)
  - `source_sha256`, `prepared_sha256`, `destination_sha256` (or `destination_absent: true`)
  - `dependency_hashes` — sorted `{path, sha256}` for local HTML dependencies
  - `shared` ownership flag
- **Module:** `plan_approval_assets.py` + `build_content_plan_snapshot()` integration.
- **Stale apply:** Any change to source, prepared, or destination asset hashes (or dependency hashes) after `--save-plan` causes `verify_approved_plan` rejection **before** writes.

### Planner / executor safety

| Behavior | Implementation |
|----------|----------------|
| Asset-only Linefolders change | `UPDATE` with `assets changed` when Markdown hashes unchanged |
| Markdown-only change | `UPDATE` with `source changed`; HTML `planned_operation: skip` |
| Empty `asset_destinations` | `asset_fingerprint_init` only when manifest assets are **IDENTICAL**; executor records `asset_destinations` + `asset_source_hashes` without rewriting identical files |
| Manual destination HTML edit (source assets unchanged) | Blocking `CONFLICT` (`destination_asset_modified`) |
| Shared asset overwrite | `SyncApplyError` on apply for `shared` / `module_shared` drift |
| Skip unchanged lesson | Requires Markdown **and** all scoped assets **IDENTICAL** + fingerprints aligned |

**State field added:** `asset_source_hashes` (per-lesson, destination → raw source SHA-256) for destination-drift detection without re-reading historical Linefolders snapshots.

### Isolated workflow tests

`scripts/content_sync/tests/test_asset_approval_workflows.py` — end-to-end isolated pilot copies covering stale asset rejection, HTML-only updates, Markdown-only skip writes, fingerprint init, and destination conflict.

---

## Regression (post phase 2)

| Suite | Result |
|-------|--------|
| `py -3 scripts\content_sync\tests\run_guarded_suite.py` | **113** tests OK, **zero** production inventory drift |
| `npm test` (Vitest) | Pass |
| `npm run build` | Pass |
| `npm run test:browser` (Playwright) | Pass |

---

## Final incremental approved plan (v3)

```cmd
npm run sync:content -- --lesson "basic-mathematics/essence-linear-algebra/05-three-dimensional-linear-transformations" --dry-run --save-plan C:\Temp\qm-pilot-incremental-plan-v3.json
```

| Check | v3 |
|-------|-----|
| `update` | 1 (`source changed` — recap Markdown) |
| `publication_ready` | true |
| `blocking` | 0 |
| `identical_assets` | 3 |
| `prepared_differences` | 0 |
| `new_assets` | 0 |
| **Approval fingerprint** | `5090bc435f3eb8621a2a1e962912ede30aa278de1282305a1d8f8b89166fa712` |
| `executable_assets` | 3 rows — all `planned_operation: skip` (2× HTML, 1× image) |
| **Expected writes on apply** | MDX: **1**; HTML: **0**; image: **0** (fingerprints initialized in state only) |

Determinism: `qm-pilot-incremental-plan-v3b.json` fingerprint **matches** v3.

**Use v3 for production apply** (not v1/v2 — pre-asset-digest fingerprints).

---

## Recommendations (not executed)

1. **Apply incremental recap** with **`C:\Temp\qm-pilot-incremental-plan-v3.json`**; first apply should write recap MDX, initialize `asset_destinations` / `asset_source_hashes`, and **not** rewrite animations.
2. Discard older plans (`qm-pilot-incremental-plan.json`, `-v2.json`) — stale vs current fingerprint rules.

---

## Restrictions observed

No production apply, no Linefolders/MDX/HTML/state/resolution edits, no baseline re-init, no Supabase, no commit/push/deploy.