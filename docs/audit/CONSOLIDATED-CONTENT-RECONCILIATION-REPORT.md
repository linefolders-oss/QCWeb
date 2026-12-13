# Consolidated content reconciliation report

**Generated:** 2026-12-13T10:16:26.916928+00:00

## Executive summary

| Metric | Value (verified) |
|--------|------------------|
| Body-difference lessons analyzed | **33** |
| Historical Obsidian files (reconciliation/migration/manual) | **29** |
| Production `source_managed` lessons | **16** |
| Production `divergent_protected` lessons | **33** |
| Staging validation rows | **33** |

Adopt-source batch for frontmatter-aligned lessons is **complete** (16 lessons). Remaining work is **educational reconciliation** for **33** lessons and **29** unmatched Obsidian files (see overlap section).

**Assumption (not verified automatically):** Obsidian path heuristics may miss renamed vault notes — check `obsidian_historical_path` per lesson.


## Ownership counts (verified from sync state)

| Classification | Count | Role |
|----------------|------:|------|
| source_managed | 16 | LF body adopted; website owns frontmatter/components |
| divergent_protected | 33 | Body difference — this reconciliation scope |
| empty_source | 9 | Protected — incomplete LF |
| partial_source | 2 | Protected — partial LF |
| website_managed | 3 | Protected — website-primary |
| transcript_reference_only | 1 | Protected |
| **Published trackable** | **64** | Matches production dashboard |

**Dashboard 48 protected** = non-source_managed trackable (33+9+2+3+1 = 48).

## Per-lesson reconciliation decisions

| lesson_id | recommended_decision | body_similarity | most_complete | staging |
|-----------|----------------------|----------------:|---------------|--------|
| `basic-mathematics/essence-linear-algebra/01-vectors` | adopt_linefolders_as_is | 0.9902 | linefolders | `docs\audit\staging-merges\basic-mathematics__essence-linear-algebra__01-vectors` |
| `basic-mathematics/products` | adopt_linefolders_as_is | 0.9565 | linefolders | `docs\audit\staging-merges\basic-mathematics__products` |
| `basic-mathematics/summation` | requires_manual_educational_review | 0.6395 | linefolders | `docs\audit\staging-merges\basic-mathematics__summation` |
| `quantum-mechanics/module-02-mathematical-foundations-part-a/linear-algebra-refresher` | merge_useful_content_from_multiple_sources | 0.8903 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-02-mathematical-foundations-part-a__linear-algebra-refresher` |
| `quantum-mechanics/module-02-mathematical-foundations-part-a/mathematical-foundations-part-a` | merge_useful_content_from_multiple_sources | 0.8471 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-02-mathematical-foundations-part-a__mathematical-foundations-part-a` |
| `quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes` | adopt_linefolders_as_is | 0.9799 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-03-qc-foundations__bloch-sphere-updated-notes` |
| `quantum-mechanics/module-03-qc-foundations/qc-foundations-linear-algebra-package` | adopt_linefolders_as_is | 0.9623 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-03-qc-foundations__qc-foundations-linear-algebra-package` |
| `quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a` | merge_useful_content_from_multiple_sources | 0.973 | obsidian_historical | `docs\audit\staging-merges\quantum-mechanics__module-03-qc-foundations__qc-foundations-part-a` |
| `quantum-mechanics/module-04-qc-foundations-continued/gates-circuits` | adopt_linefolders_as_is | 0.9885 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-04-qc-foundations-continued__gates-circuits` |
| `quantum-mechanics/module-04-qc-foundations-continued/mathematical-foundations-part-c` | adopt_linefolders_as_is | 0.9715 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-04-qc-foundations-continued__mathematical-foundations-part-c` |
| `quantum-mechanics/module-04-qc-foundations-continued/qc-foundations-part-c` | merge_useful_content_from_multiple_sources | 0.9833 | obsidian_historical | `docs\audit\staging-merges\quantum-mechanics__module-04-qc-foundations-continued__qc-foundations-part-c` |
| `quantum-mechanics/module-05-core-algorithms/core-algorithms-part-a` | adopt_linefolders_as_is | 0.9797 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-05-core-algorithms__core-algorithms-part-a` |
| `quantum-mechanics/module-05-core-algorithms/core-algorithms-part-b` | adopt_linefolders_as_is | 0.9889 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-05-core-algorithms__core-algorithms-part-b` |
| `quantum-mechanics/module-05-core-algorithms/gates-circuit-design-part-b` | adopt_linefolders_as_is | 0.9924 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-05-core-algorithms__gates-circuit-design-part-b` |
| `quantum-mechanics/module-05-core-algorithms/gates-circuit-design-part-b-practice` | adopt_linefolders_as_is | 0.9941 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-05-core-algorithms__gates-circuit-design-part-b-practice` |
| `quantum-mechanics/module-06-gates-circuits-algorithms/core-algorithms-part-c` | adopt_linefolders_as_is | 0.9889 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-06-gates-circuits-algorithms__core-algorithms-part-c` |
| `quantum-mechanics/module-06-gates-circuits-algorithms/core-algorithms-part-c-practice` | adopt_linefolders_as_is | 0.9997 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-06-gates-circuits-algorithms__core-algorithms-part-c-practice` |
| `quantum-mechanics/module-06-gates-circuits-algorithms/core-algorithms-part-c-qft` | adopt_linefolders_as_is | 0.9948 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-06-gates-circuits-algorithms__core-algorithms-part-c-qft` |
| `quantum-mechanics/module-06-gates-circuits-algorithms/core-algorithms-part-c-qft-practice` | adopt_linefolders_as_is | 0.9978 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-06-gates-circuits-algorithms__core-algorithms-part-c-qft-practice` |
| `quantum-mechanics/module-06-gates-circuits-algorithms/gates-circuit-design-part-c` | adopt_linefolders_as_is | 0.9951 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-06-gates-circuits-algorithms__gates-circuit-design-part-c` |
| `quantum-mechanics/module-06-gates-circuits-algorithms/gates-circuit-design-part-c-practice` | adopt_linefolders_as_is | 0.9928 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-06-gates-circuits-algorithms__gates-circuit-design-part-c-practice` |
| `quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e` | adopt_linefolders_as_is | 0.9968 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-07-gates-circuits-algorithms__core-algorithms-part-e` |
| `quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e-quick-revision` | adopt_linefolders_as_is | 0.9981 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-07-gates-circuits-algorithms__core-algorithms-part-e-quick-revision` |
| `quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e-solutions` | adopt_linefolders_as_is | 0.9992 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-07-gates-circuits-algorithms__core-algorithms-part-e-solutions` |
| `quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a` | adopt_linefolders_as_is | 0.9972 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-07-gates-circuits-algorithms__core-algorithms-wrap-up-part-a` |
| `quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a-solutions` | adopt_linefolders_as_is | 0.9989 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-07-gates-circuits-algorithms__core-algorithms-wrap-up-part-a-solutions` |
| `quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d` | adopt_linefolders_as_is | 0.994 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-07-gates-circuits-algorithms__gates-circuit-design-part-d` |
| `quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d-quick-revision` | adopt_linefolders_as_is | 0.9981 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-07-gates-circuits-algorithms__gates-circuit-design-part-d-quick-revision` |
| `quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f` | adopt_linefolders_as_is | 0.9344 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-08-gates-circuits-algorithms__core-algorithms-part-f` |
| `quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b` | adopt_linefolders_as_is | 0.9786 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-08-gates-circuits-algorithms__core-algorithms-wrap-up-part-b` |
| `quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e` | adopt_linefolders_as_is | 0.9743 | linefolders | `docs\audit\staging-merges\quantum-mechanics__module-08-gates-circuits-algorithms__gates-circuit-design-part-e` |
| `quantum-mechanics/supplementary/classical-bits-and-reversibility` | merge_useful_content_from_multiple_sources | 0.862 | website | `docs\audit\staging-merges\quantum-mechanics__supplementary__classical-bits-and-reversibility` |
| `quantum-mechanics/supplementary/glossary` | merge_useful_content_from_multiple_sources | 0.9465 | website | `docs\audit\staging-merges\quantum-mechanics__supplementary__glossary` |

## Task 1–2 — Thirty-three divergent lessons

Per-lesson machine-readable: `remaining-33-lesson-reconciliation.json`

Staging per lesson: `docs/audit/staging-merges/<lesson>/`

| Recommended decision | Count |
|----------------------|------:|
| adopt_linefolders_as_is | 26 |
| merge_useful_content_from_multiple_sources | 6 |
| requires_manual_educational_review | 1 |

### Category frequency (lessons may have multiple)

- **website_specific_components_or_imports**: 20
- **formatting_only**: 19
- **linefolders_lesson_embed_markup**: 18
- **missing_images_in_linefolders**: 11
- **missing_images_on_website**: 11
- **different_lesson_organization**: 4
- **mathematical_notation_conversion**: 4
- **additional_educational_explanation_on_website**: 4
- **additional_educational_explanation_in_linefolders**: 3
- **other_meaningful_differences**: 2
- **incorrect_or_conflicting_educational_content**: 1

## Task 4 — Twenty-nine historical files

`remaining-29-historical-file-decisions.json` (revalidated from preservation manifest).

Copies under `docs/audit/staging-historical/` (read-only excerpts; Obsidian untouched).

## Overlap (lessons ↔ historical)

**Verified:** basename/slug heuristics only. Rows that fan out to many unrelated lessons (e.g. generic `notes.md` under Old-Notes) are **false-positive overlaps** — use `linefolders_candidates` / `website_candidates` in the historical JSON for real mapping.

- `MyLearningNotes/02-Quantum-Mechanics-Class-Notes/07-Gates-Circuits-Algorithms/02 Core Algorithms (Part E)/practice/quick-revision.md` → quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e-quick-revision, quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d-quick-revision
- `MyLearningNotes/02-Quantum-Mechanics-Class-Notes/07-Gates-Circuits-Algorithms/02 Core Algorithms (Part E)/practice/solutions.md` → quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e-solutions, quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a-solutions
- `MyLearningNotes/02-Quantum-Mechanics-Class-Notes/07-Gates-Circuits-Algorithms/03 Core Algorithms Wrap-up Part A/practice/solutions.md` → quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e-solutions, quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a-solutions
- `MyLearningNotes/03-Quantum-Mechanics-Old-Notes/MarkdownNotes/00-why-quantum-computing/notes.md` → quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes
- `MyLearningNotes/03-Quantum-Mechanics-Old-Notes/MarkdownNotes/01-mathematical-foundations/01-scalars-and-vectors/notes.md` → quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes
- `MyLearningNotes/03-Quantum-Mechanics-Old-Notes/MarkdownNotes/01-mathematical-foundations/02-vector-notation-and-bra-ket/notes.md` → quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes
- `MyLearningNotes/03-Quantum-Mechanics-Old-Notes/MarkdownNotes/01-mathematical-foundations/03-matrix-multiplication/notes.md` → quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes
- `MyLearningNotes/03-Quantum-Mechanics-Old-Notes/MarkdownNotes/01-mathematical-foundations/04-complex-numbers-and-unitary-matrices/notes.md` → quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes
- `MyLearningNotes/03-Quantum-Mechanics-Old-Notes/MarkdownNotes/01-mathematical-foundations/05-tensor-products/notes.md` → quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes
- `MyLearningNotes/03-Quantum-Mechanics-Old-Notes/MarkdownNotes/02-quantum-computing-foundations/01-classical-bits-and-reversibility/notes.md` → quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes
- `MyLearningNotes/03-Quantum-Mechanics-Old-Notes/MarkdownNotes/02-quantum-computing-foundations/02-representing-multiple-qubits/notes.md` → quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes
- `MyLearningNotes/03-Quantum-Mechanics-Old-Notes/MarkdownNotes/02-quantum-computing-foundations/03-cnot-gate/notes.md` → quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes
- `MyLearningNotes/03-Quantum-Mechanics-Old-Notes/MarkdownNotes/02-quantum-computing-foundations/04-the-qubit/notes.md` → quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes
- `MyLearningNotes/03-Quantum-Mechanics-Old-Notes/MarkdownNotes/02-quantum-computing-foundations/05-pauli-x-gate/notes.md` → quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes
- `MyLearningNotes/03-Quantum-Mechanics-Old-Notes/MarkdownNotes/02-quantum-computing-foundations/06-hadamard-gate/notes.md` → quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes
- `MyLearningNotes/03-Quantum-Mechanics-Old-Notes/MarkdownNotes/02-quantum-computing-foundations/07-combining-x-and-h/notes.md` → quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes

## Task 5 — Staging validation (isolated)

Conversion smoke-test on `proposed-merge.md` only (production inventory unchanged).

```json
{
  "validated_lessons": 33,
  "results": [
    {
      "lesson_id": "basic-mathematics/essence-linear-algebra/01-vectors",
      "staging_valid": false,
      "issues": [
        "conversion_error:Missing image reference: concept-01.png"
      ]
    },
    {
      "lesson_id": "basic-mathematics/products",
      "staging_valid": true,
      "issues": []
    },
    {
      "lesson_id": "basic-mathematics/summation",
      "staging_valid": true,
      "issues": []
    },
    {
      "lesson_id": "quantum-mechanics/module-02-mathematical-foundations-part-a/linear-algebra-refresher",
      "staging_valid": false,
      "issues": [
        "invalid_asset_refs:27"
      ]
    },
    {
      "lesson_id": "quantum-mechanics/module-02-mathematical-foundations-part-a/mathematical-foundations-part-a",
      "staging_valid": false,
      "issues": [
        "invalid_asset_refs:23"
      ]
    },
    {
      "lesson_id": "quantum-mechanics/module-03-qc-foundations/bloch-sphere-updated-notes",
      "staging_valid": false,
      "issues": [
        "invalid_asset_refs:13"
      ]
    },
    {
      "lesson_id": "quantum-mechanics/module-03-qc-foundations/qc-foundations-linear-algebra-package",
      "staging_valid": false,
      "issues": [
        "invalid_asset_refs:25",
        "lesson_embed_not_in_staged_source"
      ]
    },
    {
      "lesson_id": "quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a",
      "staging_valid": false,
      "issues": [
        "invalid_asset_refs:3"
      ]
    },
    {
      "lesson_id": "quantum-mechanics/module-04-qc-foundations-continued/gates-circuits",
      "staging_valid": false,
      "issues": [
        "invalid_asset_refs:26"
      ]
    },
    {
      "lesson_id": "quantum-mechanics/module-04-qc-foundations-continued/mathematical-foundations-part-c",
      "staging_valid": false,
      "issues": [
        "invalid_asset_refs:16"
      ]
    },
    {
      "lesson_id": "quantum-mechanics/module-04-qc-foundations-continued/qc-foundations-part-c",
      "staging_valid": false,
      "issues": [
        "invalid_asset_refs:19"
      ]
    },
    {
      "lesson_id": "quantum-mechanics/module-05-core-algorithms/core-algorithms-part-a",
      "staging_valid": false,
      "issues": [
        "invalid_asset_refs:3"
      ]
    },
    {
      "lesson_id": "quantum-mechanics/module-05-core-algorithms/core-algorithms-part-b",
      "staging_valid": false,
      "issues": [
        "invalid_asset_refs:10"
      ]
    },
    {
      "lesson_id": "quantum-mechanics/module-05-core-algorithms/gates-circuit-design-part-b",
      "staging_valid": false,
      "issues": [
        "invalid_asset_refs:9"
      ]
    },
    {
      "lesson_id": "quantum-mechanics/module-05-core-algorithms/gates-circuit-design-part-b-practice",
      "staging_valid": true,
      "issues": []
    },
    {
      "lesson_id": "quantum-mechanics/module-06-gates-circuits-algorithms/core-algorithms-part-c",
      "staging_valid": false,
      "issues": [
        "invalid_asset_refs:9"
      ]
    },
    {
      "lesson_id": "quantum-mechanics/module-06-gates-circuits-algorithms/core-algorithms-part-c-practice",
      "staging_valid": true,
      "issues": []
    },
    {
      "lesson_id": "quantum-mechanics/module-06-gates-circuits-algorithms/core-algorithms-part-c-qft",
      "staging_valid": false,
      "issues": [
        "invalid_asset_refs:11"
      ]
    },
    {
      "lesson_id": "quantum-mechanics/module-06-gates-circuits-algorithms/core-algorithms-part-c-qft-practice",
      "staging_valid": true,
      "issues": []
    },
    {
      "lesson_id": "quantum-mechanics/module-06-gates-circuits-algorithms/gates-circuit-design-part-c",
      "staging_valid": false,
      "issues": [
        "invalid_asset_refs:10"
      ]
    },
    {
      "lesson_id": "quantum-mechanics/module-06-gates-circuits-algorithms/gates-circuit-design-part-c-practice",
      "staging_valid": true,
      "issues": []
    },
    {
      "le
```

## Manual review required

- `basic-mathematics/summation` — Large textual divergence; judge accuracy manually before merge.

## Obsidian retirement blockers

1. Complete reviewed merges for body-difference lessons (staging → Linefolders, then adopt).
2. Resolve 15 HTML + 9 MD Obsidian `requires_reconciliation` files.
3. Migrate 13 supplementary Obsidian paths into Linefolders `MyNotes/` where approved.
4. Keep verified 768-file backup until reconciliation sign-off.

## Artifacts

- `remaining-33-lesson-reconciliation.json`
- `remaining-29-historical-file-decisions.json`
- `CONSOLIDATED-MIGRATION-PLAN.md`
