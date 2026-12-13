# Obsidian retirement report (Phase 10)

## File-level audit (SHA-256)

**Generated:** `docs/audit/preservation-manifest.json`  
**Summary:** `docs/audit/preservation-summary.md`

| Tree | Files scanned (relevant extensions) |
|------|-------------------------------------|
| `C:\Personal\QuantumMechanics\Obsidian` | 750 |
| Linefolders | 756 |
| Website repository | 654 |

### Obsidian preservation classifications (content inventory)

| Classification | Count |
|----------------|------:|
| Already preserved in Linefolders **and** website (identical hash) | 335 |
| Already preserved in Linefolders only | 170 |
| **Unique educational material** (no LF/site hash match) | **244** |
| Requires human review | 1 |

**Post-reconciliation (Phase 10 follow-up):** Of **245** SHA-unmatched files, **177** reclassified as **equivalent_after_verified_transformation** after HTML embed normalization and Markdown normalization. See `docs/audit/PRESERVATION-RECONCILIATION-REPORT.md` and `preservation-decisions.json`.

Byte-level matching does **not** rely on filenames alone. Identical content under different paths appears under `already_preserved_*` groups in the manifest.

### Unique material

**244** Obsidian files have no matching SHA-256 in Linefolders or the website repo. These require **human review** before deleting `C:\Personal\QuantumMechanics\Obsidian`. Many may be alternate paths, dev utilities, PDFs, or transcripts excluded from publication but still historically valuable.

## Lesson ownership (published site)

`docs/audit/lesson-ownership.json`:

- **64** trackable lessons audited.
- **49** divergent → `source_requires_reconciliation`.
- **3** website_managed, **9** empty source, **2** partial, **1** transcript reference.

Do **not** bulk-adopt the 49 divergent lessons without per-lesson hash-bound resolutions.

## Active Obsidian dependencies

`docs/audit/obsidian-reference-audit.json` — **22** textual matches.

| Category | Finding |
|----------|---------|
| Runtime / build | **None** — `npm run build` does not read Obsidian |
| Permanent sync workflow | **Linefolders only** — `content_sync` defaults to Linefolders |
| Legacy / optional | Legacy `migrate-*.py` scripts retired 2026-12-13 (archived outside the repository) |
| Documentation | Historical references in phase reports and migration plans |

**No synchronization Obsidian dependency** for the supported daily workflow.

## Clean build verification

`npm run sync:validate -- --repo-only` succeeds without Linefolders. Production `build` succeeds without external authoring trees.

## Backup and restoration

**Utility (retired 2026-12-13 after the verified backup; archived in `C:\Personal\QuantumMechanics\Archive\Repository-Cleanup-20261213T145913Z`):** `scripts/audit/obsidian_backup.py`

**Dry-run plan:** `docs/audit/obsidian-backup-plan.json` (created on first run with `--execute` absent).

**Procedure (user-executed, not run in Phase 10):**

```cmd
cd C:\Personal\QuantumMechanics\QuantumMechanics-Learning
python scripts/audit/obsidian_backup.py
REM Review plan, then:
python scripts/audit/obsidian_backup.py --execute
```

- Archive target: `C:\Personal\QuantumMechanics\Archive\Obsidian-backup-<timestamp>.tar.gz`
- **Never overwrites** an existing archive file.
- Record SHA-256 from manifest after `--execute`.
- Restore: extract archive to a new directory; verify checksum before deleting Obsidian.

## Outstanding preservation blockers

1. **244** unique Obsidian hashes without LF/site match — review manifest and classify keep vs archive-only.
2. **49** divergent published lessons — reconciliation before treating Linefolders as sole source for those URLs.
3. **Verified backup not created** in Phase 10 — execute backup utility when approved.
4. **First production sync / baseline** not applied.

## Final retirement recommendation

### **NOT READY — PRESERVATION REQUIRED**

**Rationale:**

- Substantial Obsidian-only byte content (**244** files) remains unverified for educational uniqueness.
- Published lesson reconciliation (**49** divergent) is incomplete.
- No verified external archive was created during this phase (procedure only).

**Not** “READY FOR RETIREMENT AFTER VERIFIED BACKUP” until:

1. User-approved archive with checksum verification, **and**
2. Review of unique-file inventory with explicit keep/migrate/archive decisions, **and**
3. Agreed policy for divergent lessons, **and**
4. Successful reviewed production pilot sync (at least one lesson end-to-end).

**Functional validation** for retirement also requires completing the production rollout checklist in `CONTENT-SYNC-FINAL-REPORT.md`.

---

Nothing was deleted, moved, or renamed under `C:\Personal\QuantumMechanics\Obsidian` during Phase 10.