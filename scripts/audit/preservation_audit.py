#!/usr/bin/env python3
"""
File-level SHA-256 preservation audit: Obsidian vs Linefolders vs website repository.

Read-only. Does not modify or copy source trees.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import defaultdict
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path

_DEFAULT_OBSIDIAN = Path(r"C:\Personal\QuantumMechanics\Obsidian")
_DEFAULT_LINEFOLDERS = Path(r"C:\Personal\QuantumMechanics\QuantumMechanics-Linefolders\QuantumMechanics")
_DEFAULT_WEBSITE = Path(__file__).resolve().parents[2]

RELEVANT_EXTENSIONS = {
    ".md",
    ".mdx",
    ".html",
    ".htm",
    ".css",
    ".js",
    ".mjs",
    ".cjs",
    ".json",
    ".svg",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".pdf",
    ".txt",
    ".tex",
    ".csv",
    ".woff",
    ".woff2",
    ".ttf",
    ".less",
    ".mp4",
    ".webm",
}

SKIP_DIR_NAMES = {
    ".git",
    "node_modules",
    "dist",
    ".astro",
    "__pycache__",
    ".sync_backups",
    ".cursor",
    "agent-tools",
}

# Record but classify separately
OBSIDIAN_CONFIG_DIRS = {".obsidian", ".trash", ".stversions"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


@dataclass
class FileRecord:
    tree: str
    rel_path: str
    size: int
    sha256: str
    category: str = "content"


def classify_path(rel: str, tree: str) -> str:
    low = rel.replace("\\", "/").lower()
    if any(part in OBSIDIAN_CONFIG_DIRS for part in Path(rel).parts):
        return "obsolete_configuration"
    if tree == "website" and (low.startswith("node_modules/") or "/node_modules/" in low):
        return "reproducible_dependency"
    if low.endswith(".lock") or low.endswith("package-lock.json"):
        return "reproducible_generated"
    if "sync_journal" in low or "sync_state" in low:
        return "machine_local_state"
    return "content"


def walk_tree(root: Path, tree_name: str) -> list[FileRecord]:
    records: list[FileRecord] = []
    if not root.is_dir():
        return records
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIR_NAMES]
        base = Path(dirpath)
        for fn in filenames:
            p = base / fn
            ext = p.suffix.lower()
            if ext not in RELEVANT_EXTENSIONS and ext:
                continue
            try:
                rel = p.relative_to(root).as_posix()
            except ValueError:
                continue
            try:
                digest = sha256_file(p)
                size = p.stat().st_size
            except OSError:
                continue
            records.append(
                FileRecord(
                    tree=tree_name,
                    rel_path=rel,
                    size=size,
                    sha256=digest,
                    category=classify_path(rel, tree_name),
                )
            )
    return records


def preservation_class(
    rec: FileRecord,
    *,
    hash_index: dict[str, list[FileRecord]],
    lf_hashes: set[str],
    web_hashes: set[str],
) -> tuple[str, str]:
    peers = hash_index.get(rec.sha256, [])
    in_lf = rec.sha256 in lf_hashes
    in_web = rec.sha256 in web_hashes
    if rec.category == "obsolete_configuration":
        return "obsolete_configuration", "Obsidian app metadata; not required for Linefolders workflow"
    if rec.category == "reproducible_dependency":
        return "reproducible_generated", "npm/build artifact category"
    if in_lf and in_web:
        return "already_preserved_in_linefolders_and_website", "Byte-identical in LF and site"
    if in_lf:
        return "already_preserved_in_linefolders", "Byte-identical copy exists in Linefolders"
    if in_web:
        return "already_preserved_in_website", "Byte-identical copy exists in website repository"
    if len(peers) > 1:
        return "already_preserved_equivalent_bytes", "Identical bytes elsewhere under another path/name"
    if rec.tree == "obsidian":
        if rec.rel_path.lower().endswith((".html", ".md")):
            return "unique_educational_material", "No matching hash in LF or site — review before retirement"
        return "requires_human_review", "Obsidian-only file without hash match"
    if rec.tree == "linefolders":
        return "linefolders_only", "Authoring source not duplicated on site (may be unpublished)"
    return "website_only", "Published or generated website artifact"


def run_audit(obsidian: Path, linefolders: Path, website: Path) -> dict:
    trees = {
        "obsidian": walk_tree(obsidian, "obsidian"),
        "linefolders": walk_tree(linefolders, "linefolders"),
        "website": walk_tree(website, "website"),
    }
    all_recs = trees["obsidian"] + trees["linefolders"] + trees["website"]
    hash_index: dict[str, list[FileRecord]] = defaultdict(list)
    for r in all_recs:
        hash_index[r.sha256].append(r)

    lf_hashes = {r.sha256 for r in trees["linefolders"]}
    web_hashes = {r.sha256 for r in trees["website"]}

    inventory = []
    for r in trees["obsidian"]:
        if r.category != "content":
            continue
        pclass, reason = preservation_class(
            r, hash_index=hash_index, lf_hashes=lf_hashes, web_hashes=web_hashes
        )
        lf_match = next((x.rel_path for x in hash_index[r.sha256] if x.tree == "linefolders"), None)
        web_match = next((x.rel_path for x in hash_index[r.sha256] if x.tree == "website"), None)
        inventory.append(
            {
                "obsidian_path": r.rel_path,
                "sha256": r.sha256,
                "size": r.size,
                "linefolders_path": lf_match,
                "website_path": web_match,
                "preservation_classification": pclass,
                "recommended_action": "review" if "unique" in pclass or "review" in pclass else "none",
                "reason": reason,
            }
        )

    unique_obsidian = [i for i in inventory if i["preservation_classification"].startswith("unique")]
    stats = {
        "obsidian_files_scanned": len(trees["obsidian"]),
        "linefolders_files_scanned": len(trees["linefolders"]),
        "website_files_scanned": len(trees["website"]),
        "obsidian_content_inventory": len(inventory),
        "obsidian_unique_educational": len(unique_obsidian),
        "identical_hash_groups": sum(1 for v in hash_index.values() if len(v) > 1),
    }

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "roots": {
            "obsidian": str(obsidian),
            "linefolders": str(linefolders),
            "website": str(website),
        },
        "excluded_directory_names": sorted(SKIP_DIR_NAMES),
        "relevant_extensions": sorted(RELEVANT_EXTENSIONS),
        "stats": stats,
        "obsidian_inventory": inventory,
        "hash_collisions_sample": [
            {"sha256": k, "paths": [f"{x.tree}:{x.rel_path}" for x in v[:8]], "count": len(v)}
            for k, v in list(hash_index.items())[:50]
            if len(v) > 1
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Preservation audit (SHA-256, read-only).")
    parser.add_argument("--obsidian", type=Path, default=_DEFAULT_OBSIDIAN)
    parser.add_argument("--linefolders", type=Path, default=_DEFAULT_LINEFOLDERS)
    parser.add_argument("--website", type=Path, default=_DEFAULT_WEBSITE)
    parser.add_argument("--json-out", type=Path, default=Path("docs/audit/preservation-manifest.json"))
    parser.add_argument("--summary-out", type=Path, default=Path("docs/audit/preservation-summary.md"))
    args = parser.parse_args()

    payload = run_audit(args.obsidian, args.linefolders, args.website)
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    stats = payload["stats"]
    lines = [
        "# Preservation audit summary",
        "",
        f"Generated: {payload['generated_at']}",
        "",
        "## Roots",
        f"- Obsidian: `{payload['roots']['obsidian']}`",
        f"- Linefolders: `{payload['roots']['linefolders']}`",
        f"- Website: `{payload['roots']['website']}`",
        "",
        "## Counts",
        f"- Obsidian files scanned: **{stats['obsidian_files_scanned']}**",
        f"- Linefolders files scanned: **{stats['linefolders_files_scanned']}**",
        f"- Website files scanned: **{stats['website_files_scanned']}**",
        f"- Obsidian content inventory rows: **{stats['obsidian_content_inventory']}**",
        f"- Obsidian unique (no LF/site hash match): **{stats['obsidian_unique_educational']}**",
        "",
        "Machine-readable manifest: `preservation-manifest.json`",
        "",
    ]
    args.summary_out.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {args.json_out}")
    print(f"Wrote {args.summary_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())