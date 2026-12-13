"""
Rebuild public/ learning assets from the read-only legacy archive.

Does not modify the legacy vault. Does not write MDX or change lesson content.
Requires the legacy path used by the migration scripts (default on this machine).

Usage:
  python scripts/reproduce-public-assets.py
  python scripts/reproduce-public-assets.py --check-legacy   # fail if legacy missing

After a clean git clone (MDX + scripts committed, public/ omitted or empty), run this
then:
  python scripts/verify-lesson-embed-paths.py
  npm run build
"""
from __future__ import annotations

import argparse
import importlib.util
import shutil
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
_SCRIPTS = PROJECT / "scripts"
if str(_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS))

from content_sync.cli_bootstrap import add_source_root_argument, apply_source_root_from_args
from content_sync.migration_paths import shared_embed_root, set_migration_source_root
from content_sync.write_guard import exit_if_write_blocked

PUBLIC_EMBED = PROJECT / "public/embed"


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sync_shared_embed() -> int:
    legacy_embed = shared_embed_root()
    if not legacy_embed.is_dir():
        raise FileNotFoundError(f"Source embed folder missing: {legacy_embed}")
    PUBLIC_EMBED.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in sorted(legacy_embed.iterdir()):
        if f.is_file():
            shutil.copy2(f, PUBLIC_EMBED / f.name)
            n += 1
    print(f"Shared embed: {n} files → {PUBLIC_EMBED}")
    return n


def main() -> int:
    parser = argparse.ArgumentParser()
    add_source_root_argument(parser)
    parser.add_argument(
        "--check-legacy",
        action="store_true",
        help="Exit 1 if source embed path is missing",
    )
    args = parser.parse_args()
    apply_source_root_from_args(args)
    exit_if_write_blocked()

    legacy_embed = shared_embed_root()
    if args.check_legacy and not legacy_embed.is_dir():
        print(f"Source embed not found: {legacy_embed}", file=sys.stderr)
        return 1

    scripts = PROJECT / "scripts"
    sync_shared_embed()

    ela = load_module("migrate_ela", scripts / "migrate-essence-chapter.py")
    print("Essence chapters 01–16…")
    for row in ela.sync_all_public_assets():
        print(f"  {row['slug']}: images={row['images']} animations={row['animations']}")

    basics = load_module("migrate_basics", scripts / "migrate-basic-mathematics-topic.py")
    ela_mod = basics.load_ela_module()
    print("Summation…", basics.sync_summation_assets(ela_mod))
    print("Products…", basics.sync_products_assets())

    qm = load_module("migrate_qm", scripts / "migrate-qm-modules-01-03.py")
    ela_qm = qm.load_ela()
    print("QM modules 01–03…", qm.sync_qm_modules_public_assets(ela_qm))

    m04 = load_module("migrate_m04", scripts / "migrate-qm-module-04.py")
    mq = m04.load_migrate_qm()
    print("QM module 04…", m04.sync_module_04_public_assets(mq))

    m0508 = load_module("migrate_m0508", scripts / "migrate-qm-modules-05-08.py")
    mq2 = m0508.load_migrate_qm()
    for mod in m0508.MODULES:
        print(f"QM module {mod['num']}…", m0508.sync_module_assets(mq2, mod))

    print("Done. Run: python scripts/verify-lesson-embed-paths.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())