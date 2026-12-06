# Endless-wave adaptation research

## Original reference structure
The public reference repository's current `main` contains:
- 9 `EndlessWaves` records, all referencing the same `EndlessWave_01` command table.
- 3 `EndlessWaves_Boss` records, all referencing `EndlessWave_Boss_01` and the same `ShutenDoji_Kin` boss ID.
- The two command tables contain 54 and 32 old-format command records. The endless table uses six enemy-group tables; expanding those groups exposes 27 unique enemy IDs.
- Only 3 of those 27 endless enemy IDs have a candidate matching Kaizen EnemySchema resource path. Resource equality is a research hint, not proof of identical stats or gameplay. The original Shuten Doji boss record is not a Kaizen EnemySchema ID.

## Kaizen systems already present
- Kaizen WaveCommandSchema uses `Spawn`, `Delay`, and `MoveGate` commands, with direct enemy IDs, counts, spacing and timing. The current ten story command tables contain 188 records (171 spawns), statically validated.
- The enemy-group bundle retains legacy entries: 140 enemy-reference slots across 36 IDs do not resolve to the current Kaizen EnemySchema.
- `PlayModeSchema` sets the endless bonus interval to 10 and references missing `EndlessWaves` / `EndlessWaves_Boss` tables.
- WaveManager already reads `waveLevelMultipliersEndless`: health and damage use a base factor of 1.05 per endless step, drops 1.0. `CalcMultiplier` is linear: `1 + (factor - 1) * times`, not exponential. This is the existing author's config/code, not newly tuned.
- Current GetWaveData safely falls back to the nearest authored story wave while endless tables are absent. That prevents division-by-zero but is not an endless implementation.

## Why the original tables are not copied
Old command records encode enemy-group, command/timing and direct-enemy fields incompatible with Kaizen's new WaveCommandSchema. The source groups reference enemy IDs/resources not available in Kaizen, and the original boss is absent. Blind copying or substituting similarly named IDs would change stats, spawn patterns and progression balance.

## Safe next implementation boundary
Endless data can be authored by reusing or creating Kaizen-format spawn patterns, with the existing linear scaling and a boss cadence, but it requires an explicit balance review. Reusing the ten story command tables would be repetitive and could reintroduce tutorial delays/gate moves; using OniBoss as a Shuten Doji replacement is not verified equivalence. No endless records are committed in this audit.
## Source snapshot re-check (2026-12-02)
- Re-read the public reference repository's current `main` directly. Its `DataBundles/English/WaveSchema.txt` at blob `d5e8bb1df3750b3755760fdbfe7058295593fb2e` contains **50** records in `[Waves]`, not 90; it also contains 9 `[EndlessWaves]` records and 3 `[EndlessWaves_Boss]` records (plus multiplayer and procedural tables). No 90-record normal-wave section is present in that current snapshot. A different historical commit/tag may differ, but none has been verified here.
- The original `WaveCommandSchema.cs` is the legacy four-field model (`index`, `enemy`, free-form `command`, `enemyGroup`). Kaizen's schema is redesigned around typed `Spawn/Delay/Banner/MoveGate` commands, count/spacing/health threshold/max delay/simultaneous flags and gate positions. The original 54/32 command records therefore need semantic conversion, not field-name copying.
- This re-check does not change the existing conclusion: only 3 of 27 unique original endless enemy IDs have candidate Kaizen resource-path matches, and the original Shuten Doji boss has no Kaizen EnemySchema equivalent. No source-backed conversion is safe yet.


## 2026-12-03 reward-reference clarification
- Cross-checked the current ten Kaizen `Waves` records against `WaveRewardSchema.txt`: every `rewards` value in the ten wave records is blank. Reward records named `Reward_Wave_01`, `Reward_Wave_03`, `Reward_Wave_05`, `Reward_Wave_10`, `Reward_Wave_15`, `Reward_Wave_20`, `Reward_Wave_30`, `Reward_Wave_40`, `Reward_Wave_50`, `Daily_Challenge_Reward` and `EndlessWave_Boss_01` therefore have no current story-wave reference in this bundle.
- The runtime path grants only copper coins and pachinko balls; present/potion-style reward fields remain commented out. Do not infer the intended reward mapping from record names alone.
- This reinforces the existing rule not to fabricate wave rewards or unlocks while the campaign is still only ten authored waves. See the 2026-12-03 progress entry for the exact audit and next safe steps.


## 2026-12-06 progression index correction
- Both Profile's next-wave validation and WaveManager's actual table lookup now use a campaign-relative endless step (`waveIndex - maxBaseWave`). This corrects two off-by-one issues in the previous implementation: the first normal endless wave now maps to record 1, and the first boss cadence slot maps to boss record 1.
- Normal endless record selection excludes completed boss cadence slots, keeping the normal and boss sequences independent. Existing linear health/damage scaling and the configured boss interval are unchanged.
- Source-level regression assertions were added. Actual bundle behavior remains untested because the Kaizen endless tables are still absent.
