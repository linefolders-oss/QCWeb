# Lesson ownership recommendations

Trackable lessons: **64**
Divergent (`source_requires_reconciliation`): **49**

See `lesson-ownership.json` for per-lesson hashes and proposed resolutions.

## Transition (no automatic apply)

1. Review each `source_requires_reconciliation` lesson in the JSON report.
2. For harmless formatting-only diffs, add a reviewed hash-bound resolution.
3. For educational diffs, reconcile in Linefolders or mark `website_managed`.
4. Run `npm run sync:content -- --init-baseline --dry-run` then authorized `--init-baseline --apply`.
