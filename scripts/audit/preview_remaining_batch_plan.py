#!/usr/bin/env python3
"""Read-only batch plan preview for proposed remaining adoption resolutions."""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[1]
_ROOT = _SCRIPTS.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.config import get_source_config
from content_sync.paths import ENV_SYNC_RESOLUTIONS_PATH, ENV_SYNC_STATE_PATH, resolve_sync_state_path
from content_sync.sync_planner import SyncOpType, build_sync_plan
from content_sync.sync_state import load_sync_state

_PROPOSED = _ROOT / "docs" / "audit" / "proposed-remaining-adoption-resolutions.json"
_PRODUCTION_RES = _SCRIPTS / "content_sync" / "sync_resolutions.json"


def main() -> int:
    if not _PROPOSED.is_file():
        print(f"Missing {_PROPOSED}", file=sys.stderr)
        return 1
    proposed = json.loads(_PROPOSED.read_text(encoding="utf-8"))
    merge = {"version": 1, "resolutions": []}
    if _PRODUCTION_RES.is_file():
        prod = json.loads(_PRODUCTION_RES.read_text(encoding="utf-8"))
        merge["resolutions"].extend(prod.get("resolutions") or [])
    merge["resolutions"].extend(
        {
            "lesson_id": r["lesson_id"],
            "decision": r["decision"],
            "source_sha256": r["source_sha256"],
            "destination_sha256": r["destination_sha256"],
            "notes": r.get("notes", ""),
        }
        for r in proposed.get("resolutions") or []
    )

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".json", delete=False, encoding="utf-8"
    ) as tmp:
        json.dump(merge, tmp, indent=2)
        tmp_path = tmp.name

    os.environ[ENV_SYNC_RESOLUTIONS_PATH] = tmp_path
    os.environ.setdefault(ENV_SYNC_STATE_PATH, str(resolve_sync_state_path()))
    cfg = get_source_config()
    state = load_sync_state()
    plan = build_sync_plan(cfg, project_root=_ROOT, state=state, all_entries=True)

    adopt_ops = [
        o
        for o in plan.operations
        if o.op_type == SyncOpType.UPDATE and o.reason == "initial_adopt_source"
    ]
    executable_types = {SyncOpType.CREATE, SyncOpType.UPDATE}
    other_ops = [
        o
        for o in plan.operations
        if o.op_type in executable_types and o.reason != "initial_adopt_source"
    ]
    conflicts = [o for o in plan.operations if o.op_type == SyncOpType.CONFLICT]

    summary = {
        "resolutions_merged_file": tmp_path,
        "total_operations": len(plan.operations),
        "initial_adopt_source_count": len(adopt_ops),
        "initial_adopt_lesson_ids": [o.lesson_id for o in adopt_ops],
        "non_adopt_executable_ops": [
            {"lesson_id": o.lesson_id, "op_type": o.op_type.value, "reason": o.reason}
            for o in other_ops
        ],
        "conflicts": [
            {"lesson_id": o.lesson_id, "reason": o.reason} for o in conflicts
        ],
    }
    out = _ROOT / "docs" / "audit" / "remaining-batch-plan-preview.json"
    out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))
    try:
        os.unlink(tmp_path)
    except OSError:
        pass
    ok = (
        len(adopt_ops) == proposed.get("resolution_count", len(adopt_ops))
        and not other_ops
        and not conflicts
    )
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())