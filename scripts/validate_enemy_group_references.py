#!/usr/bin/env python3
"""Validate active EnemyGroupSchema references against active EnemySchema IDs.

This intentionally checks exact identifiers. It does not infer aliases from case,
punctuation, comments, prefab names, or display names: those require an explicit,
reviewed compatibility decision.
"""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
ENEMY_SCHEMA = ROOT / "DataBundles/English/EnemySchema.txt"
GROUP_SCHEMA = ROOT / "DataBundles/English/EnemyGroupSchema.txt"


def active_lines(path: Path) -> str:
    return "\n".join(
        line for line in path.read_text(encoding="utf-8-sig").splitlines()
        if not line.lstrip().startswith("#")
    )


def main() -> int:
    enemy_text = active_lines(ENEMY_SCHEMA)
    match = re.search(r"^\[Enemies\](.*?)(?=^\[|\Z)", enemy_text, re.M | re.S)
    if not match:
        print(f"ERROR: missing [Enemies] table in {ENEMY_SCHEMA}")
        return 2

    defined = set(re.findall(r"^  ([A-Za-z0-9_]+):\s*$", match.group(1), re.M))
    group_text = active_lines(GROUP_SCHEMA)
    referenced = set(re.findall(r"\bEnemies\.([A-Za-z0-9_]+)", group_text))
    missing = sorted(referenced - defined)

    print(f"Active enemy definitions: {len(defined)}")
    print(f"Distinct enemy-group references: {len(referenced)}")
    print(f"Unresolved exact references: {len(missing)}")
    for enemy_id in missing:
        print(f"  MISSING Enemies.{enemy_id}")

    # Missing references are reported as audit findings, not a hard build failure,
    # because the project currently contains intentionally incomplete legacy groups.
    return 0


if __name__ == "__main__":
    sys.exit(main())
