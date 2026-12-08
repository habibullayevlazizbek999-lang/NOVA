"""Merge the Academy upgrade's Russian strings into locale/content_ru.json.

Run from the project root:

    python scripts/sync_upgrade_catalog.py

The upgrade module registers every new Russian string in
``academy_upgrade.TRANSLATIONS``.  This script adds those entries to the
runtime catalog used by ``english.content_i18n``.  Existing catalog entries
always win, so legacy hand-curated translations are never rewritten.
"""
import json
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402

django.setup()

from english import content  # noqa: E402,F401 - triggers academy_upgrade.apply()
from english import academy_upgrade  # noqa: E402

CATALOG_PATH = BASE_DIR / "locale" / "content_ru.json"


def main():
    existing = {}
    if CATALOG_PATH.exists():
        with CATALOG_PATH.open(encoding="utf-8") as handle:
            existing = {str(key): str(value) for key, value in json.load(handle).items()}

    merged = dict(academy_upgrade.TRANSLATIONS)
    merged.update(existing)  # legacy translations take precedence
    added = len(merged) - len(existing)

    with CATALOG_PATH.open("w", encoding="utf-8") as handle:
        json.dump(merged, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")

    print(f"content_ru.json: {len(existing)} -> {len(merged)} entries (+{added})")


if __name__ == "__main__":
    main()
