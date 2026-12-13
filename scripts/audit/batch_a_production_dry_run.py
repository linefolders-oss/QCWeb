#!/usr/bin/env python3
"""Production dry-run with temporary lesson + asset resolutions (read-only)."""

from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[1]
_ROOT = _SCRIPTS.parent
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.paths import ENV_SYNC_RESOLUTIONS_PATH, ENV_SYNC_STATE_PATH, resolve_sync_state_path
from content_sync.plan_approval import fingerprint_snapshot, load_approved_plan

_FINAL = Path(r"C:\Temp\qm-batch-a-plan.json")
_PROD_RES = _SCRIPTS / "content_sync" / "sync_resolutions.json"
_AUDIT = _ROOT / "docs" / "audit"


def main() -> int:
    merged = json.loads(_PROD_RES.read_text(encoding="utf-8"))
    merged.setdefault("resolutions", []).extend(
        json.loads((_AUDIT / "proposed-batch-a-adoption-resolutions.json").read_text())["resolutions"]
    )
    merged["resolutions"].extend(
        json.loads((_AUDIT / "proposed-batch-a-asset-resolutions.json").read_text())["resolutions"]
    )
    tmp = Path(tempfile.mkdtemp()) / "sync_resolutions.json"
    tmp.write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")
    os.environ[ENV_SYNC_RESOLUTIONS_PATH] = str(tmp)
    os.environ.setdefault(ENV_SYNC_STATE_PATH, str(resolve_sync_state_path()))
    verify = _FINAL.parent / "qm-batch-a-plan.verify.json"
    import subprocess

    npm = "npm.cmd" if os.name == "nt" else "npm"
    for path in (_FINAL, verify):
        subprocess.run(
            [npm, "run", "sync:content", "--", "--all", "--dry-run", "--save-plan", str(path)],
            cwd=_ROOT,
            check=False,
        )
    if _FINAL.is_file() and verify.is_file():
        fp1 = load_approved_plan(_FINAL).get("fingerprint")
        fp2 = load_approved_plan(verify).get("fingerprint")
        out = {"plan": str(_FINAL), "fingerprint": fp1, "stable_repeat": fp1 == fp2}
        (_AUDIT / "batch-a-production-dry-run-result.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(out, indent=2))
    shutil.rmtree(tmp.parent, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())