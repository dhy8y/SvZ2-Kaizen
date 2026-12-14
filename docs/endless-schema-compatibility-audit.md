# Endless-wave schema compatibility audit

Date: 2026-12-14

## Scope

Compared Kaizen's current `WaveSchema`, `WaveCommandSchema`, `WaveManager`, `PlayModeSchema`, and English wave/command/group data with the corresponding public reference repository.

This is an audit, not a content import. No authored Kaizen wave records were changed.

## Verified Kaizen contracts

- `PlayModeSchema` exposes `waves`, `endlessWaves`, and `endlessBonusWaves` as `DataBundleRecordTable` fields of `WaveSchema`.
- `PlayModeSchema.txt` configures classic mode with `maxBaseWave = 10`, `bonusWaveInterval = 10`, `endlessWaves = EndlessWaves`, and `endlessBonusWaves = EndlessWaves_Boss`.
- `WaveSchema` uses a `commands` table of `WaveCommandSchema` records. Its command model is redesigned around typed `Spawn`, `Delay`, `Banner`, `MoveGate`, and `Tutorial` commands, with typed spacing, spawn thresholds, and gate positions.
- Kaizen's `WaveSchema.txt` currently contains ten records in `[Waves]`; the authored records are retained unchanged.
- Kaizen's `WaveManager.GetWaveData` resolves the normal endless table by `(waveId - 1) % tableLength + 1`, and the boss table by `waveId / bonusWaveInterval % tableLength + 1`. The table sections therefore need 1-based records.

## Reference findings

The reference `WaveSchema.txt` has `[EndlessWaves]` with nine records and `[EndlessWaves_Boss]` with three records. Its nine normal entries all point to the same `EndlessWave_01` command table. Its three boss entries point to `EndlessWave_Boss_01` and name `Enemies.ShutenDoji_Kin`.

The reference command data is not a direct fit for Kaizen:
- The reference `EndlessWave_01` command table uses `enemyGroup` records and legacy free-form `command` delay strings (for example `1,1`, `2,2`, and `4,4`).
- Kaizen's `WaveCommandSchema` instead expects explicit typed command records. Its `command` string remains a field, but the redesigned runtime uses typed command properties and its own `WaveSpawnManager`.
- The reference enemy-group tables contain IDs that must be checked against Kaizen's active `EnemySchema`; matching names alone do not prove compatible prefabs, balance, or behavior.
- The reference boss identifier `ShutenDoji_Kin` must not be copied until the exact Kaizen enemy key and associated character resources are verified.

## Safe adaptation requirements

1. Preserve `[Waves]` records 1–10 byte-for-byte.
2. Build a compatibility inventory of every enemy key used by the reference endless group tables against Kaizen's active enemy table and referenced character resources.
3. Translate each legacy delay record to an explicit Kaizen `Delay` command only after verifying the timing semantics of the original parser and Kaizen spawn manager.
4. Translate group records into explicit `Spawn` commands only after confirming the enemy IDs and quantities; retain group composition and authored timing where semantics match.
5. Confirm the boss enemy key, boss asset, scene, and reward record before adding a boss wave.
6. Add static tests that assert both endless sections exist, use contiguous 1-based indices, reference existing command tables, and reference only active enemy keys.
7. Do not generate story waves 11–100 from endless data. The 100-wave story requirement is distinct from the endless continuation and has no authored source content in the current ten-wave Kaizen file.

## Current decision

No endless records were added in this audit. The reference source establishes a reusable enemy-group pattern and a recurring Shuten Dōji boss, but its command schema and identifiers are not yet proven compatible with Kaizen. Blindly copying the original tables would risk broken references and altered gameplay.

## Files inspected

- `DataBundles/English/PlayModeSchema.txt`
- `DataBundles/English/WaveSchema.txt`
- `DataBundles/English/WaveCommandSchema.txt`
- `DataBundles/English/EnemyGroupSchema.txt`
- `Assets/Scripts/Assembly-CSharp/PlayModeSchema.cs`
- `Assets/Scripts/Assembly-CSharp/WaveSchema.cs`
- `Assets/Scripts/Assembly-CSharp/WaveCommandSchema.cs`
- `Assets/Scripts/Assembly-CSharp/WaveManager.cs`

Reference files inspected in `Decomp-And-Recomp/Samurai-Vs-Zombies-2`:
- `DataBundles/English/WaveSchema.txt`
- `DataBundles/English/WaveCommandSchema.txt`
- `DataBundles/English/EnemyGroupSchema.txt`
- `Assets/Scripts/Assembly-CSharp/WaveManager.cs`

No Unity compilation, editor import, gameplay test, or Android build was performed.

## Follow-up identifier inventory (complete EndlessWave_01 group closure)

A direct key comparison of the active Kaizen `EnemySchema.txt` against the enemy IDs referenced by the original endless enemy-group records found a hard compatibility blocker:

- Kaizen currently defines 13 active enemy keys in its English enemy table.
- The inspected original endless group tables reference 21 distinct enemy IDs.
- **0 of those 21 IDs match an active Kaizen enemy key.**

The complete `EndlessWave_01` command table references five enemy-group tables (`DC_Group_Light_Legion`, `DC_MagicUsers`, `DC_Group_Ranged_Legion`, `DC_Heavy_Hitters`, and `DC_Group_Lantern_Legion`). Resolving all five groups yields 22 distinct enemy IDs, and none match a top-level key in Kaizen's active enemy table: `h_zombie_warhammer`, `h_zombie_spear`, `taiko_drummer`, `h_zombie_sword`, `l_zombie_warhammer`, `CrawlingTorso_Hard`, `horseman`, `Zombie_Split_2`, `onibaba`, `necromancer`, `Amanojaku`, `Onmoraki`, `Onmoraki_Alt`, `h_zombie_bow_3`, `komusou_2`, `oni`, `Nio_Guardian`, `jurogumo`, `Harionago`, `chochinobake_alt`, `Chochinobake_Red`, and `nobusuma_alt`. The three boss-wave table entries separately name `ShutenDoji_Kin`, which is also not a Kaizen enemy key.

This confirms that importing the original endless group tables would create unresolved enemy references in Kaizen. It is not safe to substitute arbitrary Kaizen enemies: their roles, assets, stats, and boss behaviors are not equivalent by name. Before an adapter can be authored, each role needs an explicitly reviewed mapping to an existing Kaizen enemy or a separately implemented, asset-backed enemy definition. The Shuten Dōji boss key is also unresolved in this inventory and must not be added as a dangling reference.

Inventory method: parsed top-level record keys from Kaizen's English `EnemySchema.txt`, extracted the five nonempty `enemyGroup` references from the reference `EndlessWave_01` command table, resolved every enemy slot in those five group tables, and separately checked the reference boss table's `BossEnemy` key. This is a key-level static comparison, not proof of prefab or runtime compatibility.
