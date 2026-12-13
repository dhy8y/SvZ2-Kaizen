# Collectable runtime safety

Branch: `automation/collectable-runtime-safety-2026-12-13`

## Changes

- Wealth Charm lookup tolerates an unavailable database or missing `wealth` record. Its fallback values (range 6, minimum pull speed 1, maximum pull speed 5) are taken from `DataBundles/English/CharmSchema.txt`.
- Missing resource records are normalized to an empty array before enumeration.
- Null records, invalid enum values, and duplicate resource types are rejected with diagnostics.
- Resource templates are stored at the numeric `ECollectableType` index, not at the order in which records happen to appear in the data bundle. This preserves the legacy enum-indexed present-template contract without enabling the unfinished present feature.
- Forced resource spawning validates the enum name and verifies that a corresponding resource record exists.
- Normal resource spawning exits safely when the schema or Profile is unavailable.

## Deliberately unchanged

The five authored records in `ResourceSchema.txt` and their drop/value settings are untouched. Pachinko banking remains a separate path; there is still no Pachinko resource record. Present/potion loot remains disabled because its content tables and persistence flow are unfinished.

## Validation

Run `python3 scripts/validate_collectable_runtime.py` from the repository root. This is a source/data invariant check, not a Unity compile or gameplay test.

Unity 2017.4.40f1 compatibility has not been established by compilation in this environment.
