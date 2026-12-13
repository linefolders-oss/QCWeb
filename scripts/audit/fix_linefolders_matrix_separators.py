#!/usr/bin/env python3
"""Back up and fix doubled matrix row separators in Linefolders display math."""

from __future__ import annotations

import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[1]
_ROOT = _SCRIPTS.parent
_LF = Path(r"C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics")
_AUDIT = _ROOT / "docs" / "audit"

if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.matrix_row_separators import fix_matrix_doubled_row_separators_in_display_math  # noqa: E402


def main() -> int:
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup = _AUDIT / f"linefolders-backup-matrix-{ts}"
    changed: list[dict] = []
    for path in sorted(_LF.rglob("*.md")):
        if "node_modules" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        fixed, n = fix_matrix_doubled_row_separators_in_display_math(text)
        if n <= 0 or fixed == text:
            continue
        rel = path.relative_to(_LF)
        dest = backup / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dest)
        path.write_text(fixed, encoding="utf-8")
        changed.append({"path": str(rel).replace("\\", "/"), "replacements": n})
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "backup_root": str(backup),
        "files_changed": len(changed),
        "changes": changed,
    }
    out = _AUDIT / "matrix-separator-fixes.json"
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Changed {len(changed)} files; backup {backup}")
    print(f"Report {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())