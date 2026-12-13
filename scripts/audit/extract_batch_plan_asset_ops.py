#!/usr/bin/env python3
"""Extract non-skip executable_assets for the 14 pending adoption lessons."""

from __future__ import annotations

import json
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
PLAN = Path(r"C:\Temp\qm-remaining-14-adoption-plan.json")
OUT = _ROOT / "docs" / "audit" / "remaining-14-plan-asset-ops.json"


def main() -> int:
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    adopt_ids = sorted({o["lesson_id"] for o in plan["executable_operations"]})
    rows = []
    for entry in plan["executable_assets"]:
        if entry["planned_operation"] == "skip":
            continue
        dest = entry["destination"]
        owner = next((lid for lid in adopt_ids if dest.startswith(lid + "/")), None)
        if not owner:
            continue
        rows.append({**entry, "owner_lesson_id": owner})
    OUT.write_text(json.dumps({"lessons": adopt_ids, "operations": rows}, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT} ({len(rows)} asset ops for {len(adopt_ids)} lessons)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())