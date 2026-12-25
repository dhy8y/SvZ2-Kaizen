# Endless-wave source audit (2026-12-25)

## Verified inputs

- Kaizen `PlayModeSchema.txt` classic mode references `Waves`, `EndlessWaves`, and `EndlessWaves_Boss`.
- Kaizen `WaveSchema.txt` currently defines only `[Waves]`, with ten authored records (1–10). Those records and their titles/commands are author content and must remain unchanged.
- The current public reference snapshot's `WaveSchema.txt` contains 50 normal `[Waves]` records, 9 `[EndlessWaves]` records, and 3 `[EndlessWaves_Boss]` records. This is the verified snapshot; it does not support the often-repeated claim of 90 normal records.
- All nine reference endless entries point to `EndlessWave_01`. All three boss entries point to `EndlessWave_Boss_01` and name `Enemies.ShutenDoji_Kin` as `BossEnemy`.
- The reference `EndlessWave_01` command table has 54 indexed entries and mixes `enemyGroup` references to `DC_*` groups with legacy `command` values such as `1,1`, `2,2`, and `4,4`.
- The reference `EndlessWave_Boss_01` table has 32 indexed entries, including a direct `Enemies.ShutenDoji_Kin` spawn and the `@bossalert` command marker.

## Kaizen command contract

Kaizen's `WaveCommandSchema.cs` supports:
- `type`: Default, Spawn, Delay, Banner, MoveGate, Tutorial
- direct `enemy` plus `count`
- `spacing`, `duration`, `spawnAt`, `maxDelay`, `simultaneous`
- `banner`, `gatePos`, `tutorial`
- legacy `command` string and `enemyGroup` table reference

The runtime `WaveSchema.Initialize(..., SeededRandomizer)` explicitly expands `enemyGroup` records and limits distinct enemy types to 12. This means the old group bridge is not wholly absent; it must be validated rather than replaced.

## Adaptation blockers (do not paper over)

1. The reference `command` values are old spawn-delay/range encodings, not a proven one-to-one mapping to Kaizen's `spawnAt` / `maxDelay` enums. Preserve their intent only after tracing the old parser/runtime semantics.
2. Reference group variants contain enemy IDs not all guaranteed to exist in Kaizen's active `[Enemies]` table. Resolve every possible variant, not just one random sample, before enabling a group.
3. `@bossalert` is a legacy marker and must not be copied as an ordinary Kaizen command without finding its current UI/event equivalent.
4. The three reference boss rows repeat one boss configuration; the boss cadence and progression selection are controlled elsewhere and must be traced before deciding how the three records are selected.
5. The reference's 50 story records are not Kaizen-authored waves 11–100. Do not silently import them as if they were the author's planned 100-wave campaign.

## Safe next steps

- Trace the original parser/runtime for legacy `command` values and `@bossalert`.
- Enumerate every enemy ID in every referenced `DC_*` group variant and compare against Kaizen `EnemySchema` keys.
- Adapt only groups whose full variant set resolves, preserving Kaizen's randomized group expansion and 12-type cap.
- Add the two missing WaveSchema tables only after the runtime selection path for endless progression and boss cadence is verified.
- Keep the ten authored Kaizen story rows unchanged. Treat story content 11–100 as missing author material unless a separate authoritative source is found.

No gameplay data was changed by this audit. No Unity compilation, play-mode verification, or Android build is claimed.
