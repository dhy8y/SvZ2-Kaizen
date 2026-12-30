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


## Follow-up reference-to-Kaizen enemy audit (2026-12-26)

A complete exact-ID pass was run over every enemy variant in the six `DC_*` groups referenced by the two original endless command tables. The check compared each Kaizen group variant against keys in Kaizen's active `[Enemies]` table; it did not sample only one randomized variant.

| Referenced group | Unique enemy IDs | Unresolved IDs |
|---|---:|---:|
| `DC_Group_Light_Legion` | 9 | 8 |
| `DC_MagicUsers` | 4 | 4 |
| `DC_Group_Ranged_Legion` | 4 | 4 |
| `DC_Heavy_Hitters` | 4 | 4 |
| `DC_Group_Lantern_Legion` | 3 | 3 |
| `DC_Heavy_Infantry` | 5 | 4 |
| **Total (deduplicated)** | **27** | **25** |

The six group tables themselves exist in Kaizen, but that does **not** make them safe for endless mode: 25 of the 27 distinct IDs in their variants do not resolve to an active Kaizen enemy definition. The two exact matches are `LZombieWarHammer` and `OniSmall`.

**Decision:** do not enable these six groups in endless data yet. In particular, do not silently substitute similarly named enemies (for example `Oni` for `OniSmall`, or alternate spelling/casing) because that can change combat roles and balance. A valid adapter needs an explicit, reviewed mapping for every missing ID, or new authored Kaizen enemy definitions with verified resources and combat parameters. Until then, the reference formations remain design evidence, not import-ready data.

This is a static exact-key comparison of the fetched schemas. It does not prove that Unity resources, prefabs, animations, or runtime spawn construction are valid for any matching key.


## Correction: normalized enemy-name audit (2026-12-27)

The 2026-12-26 follow-up above used an incorrect label when it called two matches "exact". A fresh parser pass scoped to the six group tables actually referenced by `EndlessWave_01` / `EndlessWave_Boss_01` and the active `[Enemies]` section confirms:

- 27 distinct original enemy IDs occur across those six referenced groups.
- **Zero are exact string matches** against Kaizen's 13 active `[Enemies]` keys.
- Two are plausible normalized-name candidates only (case and underscore removal): `oni_small` → `OniSmall`, and `l_zombie_warhammer` → `LZombieWarHammer`.
- The other 25 IDs have no normalized-name candidate in Kaizen's active enemy table.
- The six referenced groups contain 27 distinct IDs in total; group-local counts overlap, so their unresolved counts must not be summed as a global unique count.

| Referenced group | Group variants | Distinct IDs | Normalized candidates | No candidate |
|---|---:|---:|---:|---:|
| `DC_Group_Lantern_Legion` | 4 | 3 | 0 | 3 |
| `DC_Group_Light_Legion` | 7 | 9 | 1 | 8 |
| `DC_Group_Ranged_Legion` | 3 | 4 | 0 | 4 |
| `DC_Heavy_Hitters` | 4 | 4 | 0 | 4 |
| `DC_Heavy_Infantry` | 5 | 5 | 1 | 4 |
| `DC_MagicUsers` | 4 | 4 | 0 | 4 |

**Correction to the previous paragraph:** `LZombieWarHammer` and `OniSmall` are not exact source-ID matches. They are naming candidates after normalization only. Neither is automatically accepted as a mapping: resource identity, combat properties, prefab construction and balance still need verification.

The two earlier statements that the six groups had 25 unresolved of 27 and that the two matches were exact should be read with this correction. The total counts remain 27 unique IDs and 25 with no normalized candidate; the matching classification is now explicit.

No wave data was imported or changed. This is a static name comparison only and does not establish prefab/resource compatibility.


## Runtime bridge correction and implementation (2026-12-30)

A direct trace of the Kaizen WaveSchema.Initialize(..., SeededRandomizer) output into WaveManager.Update() found a concrete compatibility defect that the earlier audit understated:

- The group expander generated records containing only enemy or command.
- Kaizen's WaveManager.Update() dispatches on WaveCommandSchema.type and ignores Default.
- Consequently, group-expanded enemies and legacy delay records were present in Commands but were not executed by the redesigned runtime.
- The legacy @bossalert marker also had no typed representation in the expanded command list, although the current runtime already supports a Banner command with the value Boss.

The feature branch now normalizes legacy commands during WaveSchema.Initialize:
- Enemy-only legacy records become typed Spawn commands with a minimum count of one.
- Numeric wait values (seconds or minimum, maximum) become typed Delay commands. Ranges use their midpoint to preserve the authored average cadence deterministically; they do not reproduce the original per-delay random distribution.
- @bossalert and @legionalert become the existing Banner command with Boss / Legion respectively.
- Numeric parsing uses invariant culture so the comma remains the range separator across locales.

Changed files:
- Assets/Scripts/Assembly-CSharp/WaveSchema.cs
- scripts/test_legacy_wave_command_bridge.py

The new Python checks are static source-regression checks only. They verify the adapter's expected mappings and locale-independent parsing, but they do not compile C# or exercise Unity's DataBundle/runtime. No endless tables were enabled because the referenced enemy groups still contain unresolved enemy definitions. The ten authored story waves are unchanged.


## Runtime safety follow-up (2026-12-30)

Further inspection of WaveManager.AnalyseWaveCommandsForStats and WaveSpawnManager.Update exposed a second concrete failure mode: the wave total was incremented for every Spawn command even when EnemiesDatabase did not contain the referenced enemy. ConstructEnemy then returned null, and the spawn manager passed that null into CharactersManager.AddCharacter. The missing spawn could leave the wave completion counter permanently above the number of enemies that can actually be killed.

The branch now makes two defensive changes:
- WaveManager counts a Spawn command only when its enemy key is non-empty and EnemiesDatabase contains that enemy.
- WaveSpawnManager adds a constructed enemy only when ConstructEnemy returns a non-null instance.

Static checks were run against the committed GitHub file contents after the updates: 6 of 6 assertions passed, covering legacy group Spawn typing, numeric Delay conversion, boss-banner conversion, invalid-enemy completion accounting, null insertion prevention, and presence of both regression test files. This is source-level validation only; Unity compilation and runtime behavior remain unverified.


## Reference command-token check (2026-12-30)

Re-parsed the original reference command tables with record-boundary-safe parsing. EndlessWave_01 contains 54 records and uses only numeric wait tokens 1,1; 2,2; 3,3; and 4,4, plus its five referenced group tables. EndlessWave_Boss_01 contains 32 records and uses numeric wait tokens 1,1; 2,2; 3,3; 4,4; and 6,6, the @bossalert marker, four group tables, and a direct Enemies.ShutenDoji_Kin record. These token forms are covered by the new typed-command adapter. This does not resolve the missing enemy IDs inside the group variants or the missing ShutenDoji_Kin definition in Kaizen, so neither endless table is enabled yet.


## Revalidated Kaizen-wide enemy-group scope (2026-12-30)

A fresh parser pass over the current master EnemySchema.txt and EnemyGroupSchema.txt confirms 13 active enemy definitions, 20 active group tables, and 44 distinct enemy IDs referenced across those group tables. Eight references resolve exactly; 36 do not. This is the Kaizen-wide legacy group audit. It is separate from the reference endless-only audit above: the six original groups used by the endless tables contain 27 distinct source IDs, zero exact matches, two normalized-name candidates, and 25 IDs with no candidate. The two candidate spellings are not approved aliases.
