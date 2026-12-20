# Endless-mode runtime audit (2026-12-20)

## Confirmed data wiring

The English `PlayModeSchema.txt` classic mode declares:

- `waves = Waves`
- `endlessWaves = EndlessWaves`
- `endlessBonusWaves = EndlessWaves_Boss`
- `maxBaseWave = 10`

The English `WaveSchema.txt` currently contains only `[Waves]` and authored records 1 through 10. It does not define either referenced endless table.

## Important distinction: ProceduralWaveSchema is not endless mode

The repository also contains `ProceduralWaveSchema.cs` and `ProceduralWaveSchema.txt`. Its data is under `[DailyChallenges]` and references `ProceduralWaves`, `HeroListSchema`, and `HelperListSchema`. It is daily-challenge configuration, not the missing `EndlessWaves` / `EndlessWaves_Boss` data. Reusing it as the endless continuation would conflate separate systems.

## Runtime observations

- `WaveSchema.Initialize(DataBundleRecordKey, SeededRandomizer)` expands `enemyGroup` command references into concrete command records. This is a viable compatibility bridge only when every selected group variant references valid enemy keys and command fields supported by Kaizen.
- `WaveSpawnManager.DelaySpawn(float)` currently only increases `mQueueTimer`; it does not own an independent explicit-delay state.
- `WaveManager.Update()` and the full `GetWaveData` / progression paths must be audited together before changing delay semantics or adding endless mode. A delay fix must not be inferred from schema comments alone.
- `WaveManager.AddSpecialRewardsToCollectables()` grants copper and Pachinko rewards, while present/potion grants remain commented out. The Pachinko resource path requires its own data validation; do not infer that the reward field is unusable merely because ordinary resource spawning lacks a Pachinko template.

## Safe next steps

1. Trace `PlayModeSchema` loading and all call sites for `endlessWaves` and `endlessBonusWaves`.
2. Inspect the original repository's corresponding schemas and runtime progression, but treat it only as reference.
3. Validate each original endless group variant against Kaizen's active `EnemySchema` and runtime asset keys before selecting it.
4. Implement a data adapter / authored Kaizen tables only after command fields, enemy keys, scene IDs, reward references, and boss handling are verified.
5. Keep story waves 1–10 byte-for-byte unchanged. No story records 11–100 are authored in the current Kaizen English wave table; missing story content must remain explicitly marked as design work, not reconstructed fact.

## Validation performed

Source inspection of these files on `master`:

- `DataBundles/English/PlayModeSchema.txt`
- `DataBundles/English/WaveSchema.txt`
- `DataBundles/English/ProceduralWaveSchema.txt`
- `Assets/Scripts/Assembly-CSharp/ProceduralWaveSchema.cs`
- `Assets/Scripts/Assembly-CSharp/WaveSchema.cs`
- `Assets/Scripts/Assembly-CSharp/WaveManager.cs`
- `Assets/Scripts/Assembly-CSharp/WaveSpawnManager.cs`
- `ProjectSettings/ProjectVersion.txt`

No Unity editor, compiler, device, or Android build was run. This document makes no gameplay or build claims.
