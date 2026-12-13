# Post–Batch A validation blockers — investigation report

**Date:** 2026-12-13  
**Scope:** Nine `REQUIRES_REVIEW` / blocking operations after successful Batch A production apply, when running `npm run sync:content -- --all --dry-run`.

Machine-readable blocker detail: [`post-batch-a-blockers-detail.json`](post-batch-a-blockers-detail.json).

---

## Executive summary

| Finding | Conclusion |
|--------|------------|
| Nine blocking operations | **False positives** for the current plan (no CREATE/UPDATE lessons). |
| Root cause | **Defect D:** empty `active_lesson_ids` was passed as `scope_lesson_ids=set()`, which is falsy in Python, so shared-asset reconciliation scanned the **entire** manifest instead of scoping to active lessons. |
| Underlying manifest rows | **Nine unique** `module_shared` images for protected/inactive supplementary lessons; latent mapping issue (`…/images/assets/images/…` vs published `…/images/…`). |
| Batch A integrity | **Preserved** — 42 `source_managed`, 22 protected, 26/26 Batch A slugs, 38 asset resolutions in production. |
| Fix applied | Planner + `collect_unresolved_shared_asset_issues` empty-scope semantics; regression test added. |
| Post-fix dashboard | `publication_ready: true`, blocking **0**, `sync:learning` → **NO CHANGES TO APPLY**. |

No production apply, state, resolutions, MDX, or `public/` changes were made during this investigation.

---

## Task 1 — The nine blockers (pre-fix)

All nine were **unique destinations** (not duplicate manifest keys). Each appeared once as a blocking `REQUIRES_REVIEW` operation with reason `shared_asset_requires_explicit_resolution:<destination>`. Owner lesson on every row: `quantum-mechanics/supplementary/why-quantum-computing`.

| # | Destination (manifest) | Published path (on disk) | Referencing lessons | Lesson status | Manifest op | Write on current plan? |
|---|------------------------|--------------------------|---------------------|---------------|-------------|-------------------------|
| 1 | `…/images/assets/images/circuit-xhxhx-from-ket0.png` | `…/images/circuit-xhxhx-from-ket0.png` | glossary, why-quantum-computing | protected / partial_source | `create` (NEW_ASSET) | **No** |
| 2 | `…/circuit-xhxhx-from-minus-ket0.png` | same basename under `…/images/` | same | same | `create` | **No** |
| 3 | `…/hadamard-unit-circle.jpg` | `…/images/hadamard-unit-circle.jpg` | same | same | `create` | **No** |
| 4 | `…/horizontal-vector-v.png` | `…/images/horizontal-vector-v.png` | same | same | `create` | **No** |
| 5 | `…/pauli-x-unit-circle.jpg` | `…/images/pauli-x-unit-circle.jpg` | same | same | `create` | **No** |
| 6 | `…/superposition-qubit-state.png` | `…/images/superposition-qubit-state.png` | same | same | `create` | **No** |
| 7 | `…/two-dimensional-complex-vector-space.png` | `…/images/two-dimensional-complex-vector-space.png` | same | same | `create` | **No** |
| 8 | `…/two-dimensional-vector-x.png` | `…/images/two-dimensional-vector-x.png` | same | same | `create` | **No** |
| 9 | `…/unit-circle-vectors.jpg` | `…/images/unit-circle-vectors.jpg` | same | same | `create` | **No** |

Common fields for all nine:

- **Source:** `MyNotes/MarkdownNotes/assets/images/<filename>`
- **Asset type:** `image`
- **Ownership:** `module_shared`
- **Source SHA-256:** equals **prepared SHA-256** (binary copy, no transform)
- **Destination SHA-256 (recorded):** `null` — manifest path does not exist on disk
- **Blocking reason:** `shared_asset_requires_explicit_resolution`
- **No** `reconcile_prepared_asset` resolution (correct — these were never part of Batch A HTML reconciliation)

Full hashes and filesystem checks: see [`post-batch-a-blockers-detail.json`](post-batch-a-blockers-detail.json).

---

## Task 2 — Root cause

### Primary defect (false-positive plan validation) — **B + D**

After Batch A, the planner produced:

- **0** CREATE / UPDATE lesson operations → `active_lesson_ids = ∅`
- **42** SKIP_UNCHANGED, **22** protected

`sync_planner.py` then called:

```python
collect_unresolved_shared_asset_issues(..., scope_lesson_ids=active_lesson_ids)
```

In `shared_asset_reconciliation.py`, filtering used:

```python
if scope_lesson_ids:  # ∅ is falsy → entire branch skipped
```

So **`scope_lesson_ids=set()` was treated like “no scope”** and every unresolved shared asset in the full manifest was elevated to blocking `REQUIRES_REVIEW`, even though **no lesson apply would touch them**.

The executor would not run those writes on this plan (no UPDATE operations → no asset apply pass for those lessons). The dashboard incorrectly showed `publication_ready: false` and `blocking operations: 9`.

### Secondary observation (latent, not current production blockers) — **manifest path**

For these nine entries, the manifest destination embeds a duplicated segment:  
`quantum-mechanics/supplementary/images/assets/images/<file>`.

Published site URLs and on-disk files use Phase-7 migration layout:  
`public/quantum-mechanics/supplementary/images/<file>` (see `preservation-manifest.json`, `chaining-x-and-h-gates.mdx`).

Hence comparison status is `NEW_ASSET` at the manifest path while the **same bytes** already exist at the flattened path. This is **not** a Batch A regression; it affects **inactive** supplementary lessons (`glossary` = `divergent_protected`, `why-quantum-computing` = `partial_source`).

If those lessons were ever adopted with resolutions, planners would need either:

- corrected destination mapping for MyNotes-relative `assets/images/` references under supplementary, or  
- explicit hash-bound asset resolutions — **not** auto-authorized by lesson `adopt_source`.

### Ruled out

- **A (genuine conflict blocking current sync):** No — no executable lesson or asset writes were planned; blockers were validation-only false positives.
- **C (inconsistent fingerprints after Batch A):** Batch A HTML reconciliations and state fingerprints for adopted lessons are consistent; the nine rows were never in Batch A scope.

---

## Task 3 — Batch A preservation

| Check | Result |
|-------|--------|
| `source_managed` lessons | **42** |
| Protected / non-managed lessons | **22** (7 `divergent_protected`, 9 `empty_source`, 3 `website_managed`, 2 `partial_source`, 1 `transcript_reference_only`) |
| Batch A slugs → `source_managed` | **26 / 26** |
| Production `reconcile_prepared_asset` resolutions | **38** (in `scripts/content_sync/sync_resolutions.json`) |
| Lesson IDs / URLs | Unchanged (investigation read-only) |
| Production inventory drift (guarded suite) | **Zero** |

Shared HTML consumers from Batch A remain on reconciled destinations; supplementary images cited above are unrelated to Batch A apply.

---

## Task 4 — Code changes (focused correction)

1. **`shared_asset_reconciliation.py`** — Treat `scope_lesson_ids is not None` with **empty set → skip all entries** (no active lessons ⇒ no shared-asset plan blockers).
2. **`sync_planner.py`** — Only invoke shared-asset collection when `active_lesson_ids` is non-empty.
3. **`test_shared_asset_reconciliation.py`** — Assert `scope_lesson_ids=set()` returns zero issues.

Shared asset protection for **active** CREATE/UPDATE lessons is unchanged.

No new production asset resolutions were activated.

---

## Task 5 — Regression and validation

| Command | Result |
|---------|--------|
| `py -3 scripts\content_sync\tests\run_guarded_suite.py` | **127/127** OK, zero production inventory drift |
| `npm run sync:content -- --all --dry-run` | publication_ready **true**, blocking **0**, skip **42**, protected **22** |
| `npm run sync:learning` | Status: **NO CHANGES TO APPLY**; conflicts **0** |
| `npm run sync:validate` | **Partial fail:** `production_build` / `dist_embeds` — no `dist/` build present (micromark parse / missing `dist/server/entry.mjs`). Unrelated to sync blockers. |
| `npm run test:browser` | **Not run** — Playwright webServer requires prior `npm run build` (same missing `dist/`). |

### Final synchronization dashboard (post-fix)

- Published lessons: **64**
- Published modules: **8**
- Unchanged lessons: **42**
- Protected lessons: **22**
- Conflicts: **0**
- Invalid references: **0**
- Missing dependencies: **0**
- Executable operations: **0**
- Blocking operations: **0**
- Publication ready: **true**
- Status: **NO CHANGES TO APPLY**

---

## Follow-up (out of scope for this fix)

1. **Supplementary image destination mapping** — Align manifest destinations with published `…/supplementary/images/` layout before any adoption of `why-quantum-computing` / `glossary`.
2. **Full validate / browser** — Run `npm run build` then re-run `sync:validate` and `test:browser` when a production build is desired.

---

## Files touched (implementation only)

- `scripts/content_sync/shared_asset_reconciliation.py`
- `scripts/content_sync/sync_planner.py`
- `scripts/content_sync/tests/test_shared_asset_reconciliation.py`
- `docs/audit/post-batch-a-blockers-detail.json` (generated read-only analysis)
- `docs/audit/POST-BATCH-A-VALIDATION-REPORT.md` (this document)