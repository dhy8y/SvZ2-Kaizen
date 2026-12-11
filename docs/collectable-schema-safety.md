## Collectable schema safety

This change hardens the live `master` implementation of `CollectableManager` without changing the authored resource values or enabling the unfinished present/potion systems.

### Changes
- Use the existing Wealth Charm data when available; fall back to its authored Resource/Charm schema values (magnet range 6, pull speeds 1 and 5) if the database/record is unavailable.
- Treat a missing Resources table as an empty collection instead of dereferencing null.
- Filter null records and duplicate collectable types before exposing the collection to spawn code.
- Size the legacy resource-template array to accommodate the loaded records and advance its index.
- Validate forced resource type strings and dictionary lookups before spawning.

### Validation / limitations
- Inspected current `master` sources: `DataBundles/English/ResourceSchema.txt`, `CharmSchema.txt`, `PlayModeSchema.txt`, `WaveSchema.txt`, and the current C# implementation.
- ResourceSchema currently defines five supported drops: copper, silver, gold, leadership, and soul. No present/potion behavior was re-enabled.
- No Unity editor/license is available in this run; compilation and gameplay are **not verified**. No APK was built.
- This PR is based on current `master`; prior references to `chatgpt/unity-2022-migration` could not be fetched through the connected repository (404), so no unverified historical commits are assumed.

### Follow-up enum/schema cross-check (2026-12-11)

- Compared the current `ECollectableType` enum with `DataBundles/English/ResourceSchema.txt`.
- The enum includes `pachinkoBall` (value 7), but the current `[Resources]` table defines only `copperCoin`, `silverCoin`, `goldCoin`, `leadership`, and `soul`. There is no `pachinkoBall` ResourceSchema record.
- Consequently, `ForceSpawnResourceType("pachinkoBall", ...)` is now safely rejected by the new dictionary guard; it does not create a collectable. Pachinko balls may still be granted through the separate wave-spoils banking path, so this finding does not prove that all pachinko rewards are broken.
- Do not add a guessed prefab or drop rate. Confirm the intended Kaizen pachinko acquisition path and prefab before adding a schema record.
- The present-related `mResourceTemplates` consumers remain commented out. Their current sequential initialization should not be treated as a restored present implementation or relied on until the enum-indexed template contract is deliberately repaired and tested.
- Validation in this run was source/data inspection only. No Unity compile, runtime test, or APK build was performed.
