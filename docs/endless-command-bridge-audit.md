# Endless command bridge audit

Date: 2026-12-15  
Base inspected: `master`  
Reference: `Decomp-And-Recomp/Samurai-Vs-Zombies-2` `main`

## Corrected architectural finding

The original endless command data is not wholly foreign to Kaizen's redesigned command system. Kaizen's `WaveCommandSchema` still exposes:

- `enemyGroup` as a `DataBundleRecordTable` filtered to `EnemyGroupSchema`;
- `command` as a string;
- explicit `type`, `enemy`, `count`, `spacing`, `duration`, `spawnAt`, `maxDelay`, `simultaneous`, `banner`, `gatePos`, and `tutorial` fields.

More importantly, `WaveSchema.Initialize(record, randomizer)` still expands `enemyGroup` references. It reads group records, chooses a group variant deterministically through the supplied `SeededRandomizer`, and converts each group's enemy quantities into raw commands. It also retains the legacy `command` field in generated wait commands. Therefore, a compatibility path exists for some original group-based waves; the previous conclusion that the whole original command representation had no bridge was too broad.

## Confirmed data inventory

### Kaizen

- `WaveSchema.txt` contains only `[Waves]` with ten authored records.
- `WaveCommandSchema.txt` contains `[Wave_001]` through `[Wave_010]`.
- The authored command types present are `Delay`, `Spawn`, and `MoveGate`.
- `WaveCommandSchema.Type.Delay` is explicitly commented `not yet implemented`; this is a runtime blocker for commands that depend on it until the command executor is inspected/fixed.
- `EnemyGroupSchema.txt` contains 20 tables, including the five group tables used by the original normal endless command table.
- `EnemySchema.txt` contains 13 active enemy records: HoppingTorso, Unstoppable, ZombieLegs, LZombieMelee, LZombieSword, LZombieAxe, LZombieSpear, Nobusuma, LZombieArcher, Chochinobake, LZombieWarHammer, OniBoss, and OniSmall.

### Original reference

- `WaveSchema.txt` contains `[EndlessWaves]` (9 records) and `[EndlessWaves_Boss]` (3 records).
- The nine normal endless records all point to `EndlessWave_01`.
- The three boss records point to `EndlessWave_Boss_01` and name `Enemies.ShutenDoji_Kin` as BossEnemy.
- `EndlessWave_01` references these group tables: `DC_Group_Light_Legion`, `DC_MagicUsers`, `DC_Group_Ranged_Legion`, `DC_Heavy_Hitters`, and `DC_Group_Lantern_Legion`.

## Compatibility boundary

The five referenced group-table names exist in Kaizen's `EnemyGroupSchema.txt`, so group-table lookup itself is not the blocker. However, the group contents include enemy IDs that are not in Kaizen's active `EnemySchema.txt` (for example `h_zombie_warhammer`, `taiko_drummer`, `necromancer`, `Amanojaku`, `Nio_Guardian`, and `ShutenDoji_Kin`). The groups are therefore not safe to activate wholesale merely because their table names match.

A valid adapter must either:
1. restrict/transform each group variant to confirmed Kaizen enemy records and preserve meaningful role/quantity as closely as possible; or
2. add a missing enemy record only after its prefab, character data, animation/behavior, localization and other runtime dependencies are verified.

Do not silently map unrelated enemies to these IDs. In particular, do not map the original Shuten Doji boss to Kaizen's `OniBoss` without verifying that the latter is the intended same character and has compatible prefab/runtime data.

## Important implementation risks

- `Delay` is declared but commented as not implemented. Inspect the wave command executor before enabling the imported endless data.
- The legacy `command` string is still used by group expansion to express wait ranges (e.g. `minWaitTime, maxWaitTime`). Confirm the executor still parses this field; do not assume the new `Delay.duration` path is interchangeable.
- The boss command table must be audited separately from the normal endless group table.
- The original boss scene/music/reward identifiers are not proof that those records exist in Kaizen.
- The ten authored Kaizen story waves and their command tables must remain unchanged.

## Next safe steps

1. Inspect the wave command executor and confirm how `command`, `Delay.duration`, `maxDelay`, and group-expanded records are consumed.
2. Parse every variant in the five referenced group tables and classify each enemy against Kaizen's active enemy database and prefab dependencies.
3. Build a deterministic, validated Kaizen-compatible endless group set rather than copying invalid variants.
4. Audit `EndlessWave_Boss_01`, the boss enemy record and its asset dependencies independently.
5. Only then add `EndlessWaves` and `EndlessWaves_Boss` to Kaizen's `WaveSchema.txt` and add command data under the redesigned schema.

No runtime data was changed in this audit. No story content or enemy substitutions were invented.
