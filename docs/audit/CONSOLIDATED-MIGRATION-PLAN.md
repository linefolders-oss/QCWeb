# Consolidated migration plan (reconciliation → Linefolders → adopt)

**Generated:** 2026-12-13T10:16:26.916928+00:00  
**Do not execute production apply or activate resolutions from this document without review.**

## Current ownership (verified)

```json
{
  "sync_state_classifications": {
    "divergent_protected": 33,
    "source_managed": 16,
    "empty_source": 9,
    "website_managed": 3,
    "partial_source": 2,
    "transcript_reference_only": 1
  },
  "published_trackable_lessons": 64,
  "source_managed": 16,
  "divergent_protected": 33
}
```

## Batch groups

### A — Safe after merge review (26 lessons)

Heuristic `adopt_linefolders_as_is` after you confirm `content-diff.md` — notation/format only.

- `basic-mathematics/essence-linear-algebra/01-vectors`
- `basic-mathematics/products`
- `quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes`
- `quantum-mechanics/module-03-qc-foundations/qc-foundations-linear-algebra-package`
- `quantum-mechanics/module-04-qc-foundations-continued/gates-circuits`
- `quantum-mechanics/module-04-qc-foundations-continued/mathematical-foundations-part-c`
- `quantum-mechanics/module-05-core-algorithms/core-algorithms-part-a`
- `quantum-mechanics/module-05-core-algorithms/core-algorithms-part-b`
- `quantum-mechanics/module-05-core-algorithms/gates-circuit-design-part-b`
- `quantum-mechanics/module-05-core-algorithms/gates-circuit-design-part-b-practice`
- `quantum-mechanics/module-06-gates-circuits-algorithms/core-algorithms-part-c`
- `quantum-mechanics/module-06-gates-circuits-algorithms/core-algorithms-part-c-practice`
- `quantum-mechanics/module-06-gates-circuits-algorithms/core-algorithms-part-c-qft`
- `quantum-mechanics/module-06-gates-circuits-algorithms/core-algorithms-part-c-qft-practice`
- `quantum-mechanics/module-06-gates-circuits-algorithms/gates-circuit-design-part-c`
… and 11 more

### B — Reviewed content merges (6 lessons)

Edit `docs/audit/staging-merges/.../proposed-merge.md` → copy approved text into Linefolders (manual), then hash-bound adopt.

- `quantum-mechanics/module-02-mathematical-foundations-part-a/linear-algebra-refresher`
- `quantum-mechanics/module-02-mathematical-foundations-part-a/mathematical-foundations-part-a`
- `quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a`
- `quantum-mechanics/module-04-qc-foundations-continued/qc-foundations-part-c`
- `quantum-mechanics/supplementary/classical-bits-and-reversibility`
- `quantum-mechanics/supplementary/glossary`

### C — Manual educational review (1 lessons)

Do not auto-merge.

- `basic-mathematics/summation`

### D — Historical asset migrations (13 files)

See `remaining-29-historical-file-decisions.json` → `staging_copy`.

### E — Archive-only

177+ Obsidian files equivalent after transform; 39 README/index — retain backup only.

## Suggested execution sequence

1. **Historical HTML reconcile (6)** — basename drift in `preservation-decisions.json`.
2. **Batch B merges** — QM module notes with largest website-only sections (use `sections_added_from_website`).
3. **Essence / BasicMath** lessons with high `body_similarity_ratio` → fast merges.
4. **Batch C manual** — conflicting content lessons last.
5. Re-run `py -3 scripts\audit\consolidated_content_reconciliation.py` after Linefolders edits.
6. Prepare hash-bound `adopt_source` resolutions (separate JSON, not activated).
7. `npm run sync:content -- --all --dry-run --save-plan` per batch scope.

## Commands (Windows CMD, preview only)

```cmd
cd /d C:\Personal\QuantumMechanics\QuantumMechanics-Learning
py -3 scripts\audit\consolidated_content_reconciliation.py
py -3 scripts\content_sync\tests\run_guarded_suite.py
npm run sync:content -- --lesson "<lesson-id>" --dry-run
```

## Restrictions

No production apply in this plan document. Linefolders/Obsidian/production MDX edited only by you after reviewing staging.
