# Kaizen project progress

**Snapshot:** 2026-11-28  
**Feature branch:** `chatgpt/unity-2022-migration`  
**Pull request:** [#1 — Prepare Unity 2022.3 Android migration](https://github.com/dhy8y/SvZ2-Kaizen/pull/1)  
**Rough overall completion estimate:** 10% (not a measured metric; the project is still not playable or build-verified).

## Completed this run
- Added `scripts/validate_kaizen_data.py` and `.github/workflows/validate-data.yml`, a no-license static check of story-wave data.
- Passed the latest static validation: **0 errors, 29 warnings**. The warnings represent unfinished endless/multiplayer/procedural wave tables, unused/unsupported rewards, and legacy enemy groups with missing IDs.
- Added a guard for a missing gate-marker container in `InGameImpl.InitializeWaveManager`.
- Added diagnostics for unused reward entries and reward fields not currently processed.
- Added `docs/legacy-enemy-resource-map.md`: a research-only map for 19 old enemy IDs that share resources with 11 Kaizen enemy records. It does not convert data or claim gameplay equivalence.
- Updated Android workflow so it skips with a clear notice when the legitimate `UNITY_LICENSE` secret is absent, instead of failing before Unity starts.

## Current verified baseline
- Kaizen: 10 authored story waves, 10 matching command tables, 13 enemy records, 1 active hero record. All current wave command enemy references and story scene/hero references resolve.
- Original public reference: 50 story waves, 9 endless waves, 3 endless boss waves, 78 command tables, 103 enemy IDs. Resource mapping shows no fully compatible waves 11–50: 29 partially mapped and 11 with no mapped enemy types.
- `ProjectSettings/ProjectVersion.txt` remains Unity 2017.4.40f1. Unity 2022.3 import/compile/runtime is not verified.
- Android workflow succeeded by **skipping the build** because `UNITY_LICENSE` is not configured. No APK exists.

## Remaining blockers / next work
1. Obtain a legitimate Unity license and configure it privately in GitHub Actions repository secrets; never paste it into chat.
2. Perform the Unity 2022.3 migration/import and resolve package/API/build errors using the Unity Editor/CI.
3. CI statically checks gate markers and both spawn-area BoxCollider references for all scenes referenced by the currently authored story waves; non-story scenes remain unaudited, and no Unity scene import/runtime test has been done.
4. Finish the reward collection/banking path and wire safe authored wave rewards only after their intended values are reviewed.
5. Rebuild missing endless tables with a separate endless progression, scaling and periodic bosses. Do not use a repeat-the-last-story-wave fallback as the finished mode.
6. Design/adapt the missing story waves to reach 100 without fabricating author-authored content or blindly copying original enemy stats/commands.
7. Verify playability and the APK on a real Android device, including 20:9 and 21:9.

## Commits from this run
- `1aa8f9d` — static validator
- `adeaa23` — validator workflow
- `02e2fb3` — guard absent gate-marker container
- `eaef339` — reward audit warnings
- `55e90eb` — correct legacy enemy-reference regex
- `87b8835` — skip build when license secret is absent
- `3919c3f` — keep validator compatible with future wave-count expansion
- `a13c10b` — candidate enemy-resource mapping research


## 2026-11-23 security review
- Found a tracked Android keystore at repository root on both the feature branch and default branch. Its filename explicitly indicated a password. The binary was not downloaded or inspected.
- Removed it from the feature branch and added ignore rules for local signing material; added `docs/signing-key-remediation.md`.
- The default branch and Git history still contain the file until the PR is merged/owner performs cleanup. Treat the old signing key as compromised and rotate/revoke it if it was used. No history rewrite was performed.


## 2026-11-23 follow-up
- Added runtime guards for daily challenge data: missing/empty `ProceduralWaves`, no date schedule match, empty pools, disabled/missing challenge records, and invalid referenced waves now leave the challenge unavailable with a warning rather than indexing an empty list or dereferencing null. Non-daily profile cleanup no longer assumes helper/ability lists were allocated.
- `WaveManager` now refuses to load a selected wave when its data or scene is missing, and daily challenge lookup reports a missing cached challenge rather than dereferencing null.
- Security review found the Android signing keystore committed at the repository root (its filename exposed that it had an associated password). It was removed from this feature branch and ignored; a separate non-draft cleanup PR #2 targets `master`. Treat the signing key as compromised and rotate/revoke if used. The file still exists on `master` and in history until cleanup/merge; no history rewrite was performed.
- CI after the previous commit: static audit passed with 0 errors/29 warnings. Android job succeeded only by skipping Unity due to absent `UNITY_LICENSE`; no APK.
- Current C# guards are not compiler-verified because Unity import/build remains blocked by license/editor availability.

- Follow-up validation on feature-branch head `60db76d`: GitHub Actions data audit completed successfully (**0 errors, 29 warnings**); warnings remain the documented missing modes/reward/enemy-group references. Android workflow reports success because both Unity build and artifact upload were skipped (no `UNITY_LICENSE`).
- A delimiter-balance structural scan of the edited `Profile.cs` and `WaveManager.cs` passed; this is not a C# compile or Unity test.
- Opened non-draft security cleanup PR [#2](https://github.com/dhy8y/SvZ2-Kaizen/pull/2) against `master`. Both PR branches' tip trees no longer contain the keystore path, but default branch/history are still exposed until owner merges and handles history/key rotation.
- Latest feature-branch commits: `a37604a` (daily challenge guard), `56de331` (invalid wave launch guard), `60db76d` (progress/PR update).
- Rough project completion estimate updated to **10%**; this is a milestone estimate, not a measurable code coverage or playable-build score.


## 2026-11-24 daily-challenge safety and audit follow-up
- Hardened `Profile.RefreshDailyChallenge`: candidates are filtered to have an authored wave with a scene and commands plus at least one hero currently present in `HeroesDatabase`. The selection method now returns safely when no valid hero remains, rather than indexing an empty hero pool. Missing helper-list tables and stale helper IDs are skipped safely.
- Expanded the license-free validator to parse all Kaizen wave-command records, validate command types/enemy references/spawn counts and numeric fields, and audit daily-challenge schedule/pool/hero/helper references. Legacy enemy-group missing IDs are summarized to keep output manageable.
- These are defensive checks only: daily challenges remain unavailable because `ProceduralWaves` is absent; only `HeroBalanced` is active, while several challenge pools target commented-out heroes; only four helper records are currently active and many legacy challenge pools reference inactive allies.
- GitHub Actions on the current branch head passed: **0 errors, 16 aggregated warnings**. It parsed 188 wave-command records (171 spawns), checked the active story wave references, and summarized unfinished modes/legacy data. The Python audit is not a Unity compile.
- No campaign/endless data was fabricated and no story wave balance changed. Current completion estimate remains **10%** (not a test-coverage metric).
- Commits: `f7c600f` (daily-challenge runtime guard), `2c9ca1d` (command/challenge audit), `c15f1ca` (regex fix), `a0d9220` (spawn validation), `b500239` and `502c61a` (warning aggregation).


## 2026-11-24 endless-source/security follow-up
- Research against the reference repository's current `main`: 9 endless entries share one legacy command table; 3 boss entries share another and use the old Shuten Doji ID. Expanding the six enemy groups gives 27 distinct enemy IDs, only 3 resource-path candidate matches in Kaizen. The legacy group audit still finds 140 missing enemy slots across 36 IDs. No endless data was copied.
- Confirmed existing endless scale config is linear: health/damage 1.05 per step, drops 1.0; `CalcMultiplier` is `1 + (factor - 1) * times`. Boss cadence is 10. See [endless adaptation notes](docs/endless-adaptation-notes.md).
- Security audit found credential-like service configuration values in tracked `ConfigSchema.txt` (monetization, matchmaking/platform, push and attribution integrations). Values were not copied or exposed. Added owner-remediation guidance to security PR #2; rotate/revoke if valid and remove/migrate after assessing integration dependencies.
- Tooling mistake: the endless research note was briefly committed to default branch by omitting a branch argument; I immediately deleted it from the default branch and re-created it on this feature branch. No code/data changed on default branch; the two documentation commits remain visible in history.


## 2026-11-24 scene gate-marker validation
- The static audit now reads referenced Unity scene YAML on CI and checks contiguous `RGatePosition1..N` markers against each authored story `MoveGate` command. The current story scenes passed this check with no gate-position warnings; this is a static YAML check, not scene import/play testing.
- Current branch CI commit `01def564`: **0 errors, 16 warnings**; 10 story waves, 10 command tables, 188 commands (171 spawns), 13 enemy IDs, one active hero. Warnings remain the missing endless/multiplayer/procedural records, inactive challenge roster references, legacy enemy groups, and incomplete rewards.
- Android CI still reports success by skipping Unity and APK upload because `UNITY_LICENSE` is not configured. No Unity compile, device run or APK is claimed.
- Commit: `01def564` scene marker audit, `8bd7a567` contiguous marker count correction. The endless research note is on this feature branch; the accidental default-branch documentation commit was removed immediately and verified absent at the branch tip (history retains the commits).


## 2026-11-25 follow-up
- Fixed a boundary bug in `WaveManager.SpawnRandomEnemy`: Unity integer `Random.Range` excludes its upper bound, so the prior `Count - 1` skipped the final pool entry. The method now guards a null/empty pool and selects over `[0, Count)`.
- `SpawnLegendaryStrikeEnemy` now treats a null/empty legendary list as unavailable and falls back to the ordinary guarded pool.
- `SpawnExtraEnemy` rejects null/empty IDs and skips failed enemy construction rather than adding a null character.
- `ReplaceHelperWithEnemy` now leaves the original helper alive when the replacement cannot be constructed; previously it could destroy the helper after a failed spawn.
- Added four source-level regression assertions in `scripts/test_wave_manager_safety.py`, wired into the license-free CI workflow. These checks verify the guard/bounds patterns only; they are **not** Unity compilation or runtime tests.
- Commits: `f1df109` (random/empty pool guard), `97bc494` (invalid extra enemy ID guard), `d558afb` (source-level regression checks), `b83e519` (CI integration).
- GitHub Actions for the new head `b83e519` were queued at the time of this log update; the earlier data audit at `97bc494` succeeded. The Android workflow still cannot run Unity without a legitimate `UNITY_LICENSE` secret and therefore produces no APK.
- Overall estimate remains **10%**: this is a small reliability improvement; story expansion, endless, Unity migration and play verification are still unstarted/blocked.

- Additional progression audit found a stale hard-coded save migration boundary at wave 50 in `Profile.PostLoadSyncing`. Replaced it with the configured play-mode `maxBaseWave`, so the migration follows the campaign length (10 now, planned 100) instead of an old original-game constant. This is a source change only; profile migration behavior is not runtime-tested.
- Added a source-level check for the configured campaign boundary. CI at `6bf4bfb` passed the five static regression checks and schema audit; this still does not prove runtime save behavior.


## 2026-11-26 malformed wave-data safety follow-up
- `WaveManager` now handles an unavailable wave schema or null command array as an empty wave rather than dereferencing it. Null command records are skipped so a malformed table cannot permanently stop command progression.
- Wave enemy-count analysis skips Spawn commands without a direct enemy reference (enemy-group commands are not implemented in the redesigned runtime), preventing a missing direct enemy key from causing a null dereference or leaving the expected count stuck.
- `WaveSpawnManager.QueueSpawns` validates the command, direct enemy key and manager before queueing. It uses the command's own `maxDelaySeconds` instead of dereferencing `NextCommand`, keeping the delay associated with the command and safe when there is no following command.
- Expanded source-level regression tests from 5 to 7 checks. The first run exposed a bug in the test helper (it searched the WaveManager file when testing WaveSpawnManager); fixed the helper and re-ran CI.
- Final CI run on commit `62c2c42` passed **7 source-level regression tests** and the data audit (**0 errors, 16 warnings; 10 story waves, 188 commands / 171 spawns, 13 enemy IDs, 1 active hero**). [Run](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/45807636055)
- Android workflow completed but skipped Unity compilation and APK upload because no legitimate `UNITY_LICENSE` secret is configured. No APK, Unity import, C# compilation, gameplay or device verification.
- Commits: `0bf9c5f` wave-data guards; `7c78cb5` spawn-queue guards; `272cd00` tests; `a7f6b6f` test source-selection fix; `62c2c42` regression helper correction.
- Estimate remains **10%**. This hardens failure behavior; it does not add campaign or endless content.


## 2026-11-27 spawn-construction hardening
- WaveManager.ConstructEnemy(string) now checks that the active stage has an enemiesSpawnArea collider before reading its size/position. A missing collider logs a clear error and returns null; the spawn manager's existing failed-spawn accounting lets the wave progress instead of crashing.
- SpawnEnemy now checks loaded CharacterData and CharactersManager before using them. Missing runtime dependencies fail cleanly and return null.
- Added two source-level regression checks for these guards; the method extractor now supports non-void C# return types.
- Expanded the static scene audit to inspect serialized enemiesSpawnAreaRight and helpersSpawnAreaLeft references, requiring non-zero local BoxCollider (Unity class ID 65) references when scene text is available. If a scene cannot be read by the static checker, it emits a warning rather than pretending it was inspected.
- CI on commit 08b1ebbb passed **9 source-level checks** and the data audit (**0 errors / 16 warnings; 10 story waves, 188 commands / 171 spawns, 13 enemy IDs, 1 active hero**). Validation run: https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/45988159903. The follow-up scene-collider audit commit 37a8ae7 is awaiting CI at this update.
- Android CI again completed by skipping Unity and APK upload because no legitimate UNITY_LICENSE secret is configured. No Unity import/compile, gameplay test or APK.
- Commits: d0defd3 spawn-area/runtime-manager guards; 08b1ebb regression tests; 37a8ae7 scene collider validation.
- Estimate remains **10%**. Reliability work only; campaign/endless content and Unity migration remain unbuilt.


## 2026-11-27 validation complete
- The scene collider audit passed on commit 37a8ae7: the story scenes readable by CI have non-zero local BoxCollider references for both spawn-area fields. The validator does not import scenes into Unity.
- Hardened Profile.GoToNextWave: it no longer dereferences a missing wave schema or empty recommendedHero key when advancing; it logs a warning and preserves the current hero selection.
- Added a regression assertion for the progression guard. Latest CI at commit 13e36dc passed **10 source-level tests**, and static data audit passed (**0 errors / 16 warnings; 10 story waves, 188 commands / 171 spawns, 13 enemy IDs, 1 active hero**). [Validation run](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/45988476452)
- Android workflow completed with a skip notice: Unity build and APK upload did not run because UNITY_LICENSE is not configured. [Android workflow](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/45988469387)
- Commits from this run: d0defd3 (spawn area/dependency guards), 08b1ebb (tests), 37a8ae7 (serialized collider validation), 053c542 (next-wave hero guard), 13e36dc (regression test).
- No Unity compilation, scene import, gameplay or device test is claimed. Overall estimate remains **10%**.


## 2026-11-27 additional content-source check
- Checked WaveSchema.txt in three public Kaizen forks (KojoBailey, bmjoy and Kolyn090): each still contains only the same 10 authored story records; none supplies additional campaign or endless data.
- The author's separate SvZ2 Wave Editor repository is explicitly marked in-development with no releases. It confirms the new Kaizen-specific format is intentional, but is not yet a usable content source.
- This strengthens the source-content blocker: do not fabricate 90 waves or silently convert original enemy groups. Continue with system reliability and prepare a reviewed wave authoring plan until verified content is available.


## 2026-11-28 wave registration safety follow-up
- Guarded WaveManager helper-replacement, extra-enemy, and authored-boss registration paths against a missing CharactersManager; failed helper replacement preserves the helper, and failed boss registration decrements the expected count without going negative.
- WaveSpawnManager now checks both the WaveManager and CharactersManager before queued enemy registration and decrements expected spawn count safely if the manager is missing.
- Added four source-level regression assertions covering these paths. CI is pending; these assertions do not prove Unity compilation or runtime behavior.
- Commits: `627e587` (WaveManager registration guards), `559e6d7` (spawn-queue manager guard), `d8afb24` (regression checks).
- No new campaign/endless data. Unity migration and APK remain blocked by missing Unity license/editor verification. Estimate remains 10%.

- Initial regression run failed one test because the helper selected the nested timer's `Update()` instead of WaveSpawnManager's update. The test was corrected to anchor extraction at the outer class; rerun is pending. This is a test harness correction, not a gameplay code rollback.
- Test fix commit: `10dbd17`.

## 2026-11-28 reward-path guard
- `AddSpecialRewardsToCollectables` now validates wave data, Profile, unlock state and CollectableManager before granting the two currently supported resources (copper coins and pachinko balls). Missing manager warns instead of dereferencing null.
- This does not restore the unsupported reward/present fields; no reward balance/data was changed.
- Added a source-level assertion for the reward path. CI is pending; not Unity-compiled.
- Commit: `415d84b` (guard), `7170db1` (test).


## 2026-11-28 verification results
- Final CI on commit `0608c30` passed **15 source-level regression tests** and the static data validator: **0 errors / 16 warnings**, 10 story waves, 188 commands (171 spawns), 13 enemy IDs, 1 active hero. [Run](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/46139367195)
- The new assertions cover missing manager guards in helper replacements, extra spawns, bosses, queued spawns, and reward grants. These are source assertions only; no Unity compilation/runtime test.
- Android CI on commit `0608c30` completed but **skipped** Unity build and APK upload because no `UNITY_LICENSE` is configured. [Run](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/46139362810)
- Commits from this follow-up: `627e587`, `559e6d7`, `d8afb24`, `10dbd17`, `9ad5017`, `415d84b`, `7170db1`, `0608c30`.
- One regression-test attempt failed because the selector chose a nested timer Update method; the selector was anchored to WaveSpawnManager's outer Update, and final CI passed. No gameplay code was rolled back.
- No campaign/endless content was added; reward collection remains limited to copper coins/pachinko balls, and all other reward fields remain unsupported.
- Estimated completion remains **10%**. The project still lacks 100-wave data, working endless tables, Unity 2022 import/compile verification, a built APK, and device gameplay testing.

## 2026-11-29 null-data guard follow-up
- Guarded helper corruption replacement against a missing/empty swap table and malformed entries (null record or null helper/enemy keys); invalid records are skipped without destroying the helper.
- Guarded enemy death resource drops against null character/type and a missing CollectableManager.
- Added two source-level regression checks. These are static assertions, not Unity compilation/runtime tests.
- Commits: `a35603a` (WaveManager guards), `82acab4` (tests).
- CI was triggered by these branch commits; results are pending. No new wave content or balance values.
- Overall completion remains **10%**. The Unity editor/license, authored campaign data, endless tables, and device gameplay verification remain blockers.

- Follow-up: `FlashBanner` now validates BannerManager and InGameImpl before constructing/showing Legion/Boss banners. Missing presentation managers log a warning and no longer interrupt wave flow. Added a source assertion; CI pending. Commits: `9705ed2`, `87c0399`.

## 2026-11-29 CI results
- Validation on `1bc4eec`: **18 source-level regression tests passed**, data audit **0 errors / 16 warnings** (10 story waves, 188 commands / 171 spawns, 13 enemy IDs, 1 active hero). [Run](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/46257415279)
- Android workflow completed successfully but skipped Unity build and artifact upload because the `UNITY_LICENSE` secret is absent. [Run](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/46257411659)
- CI validates source assertions and text schemas only. No Unity import/compile, runtime, device test or APK was performed.


## 2026-11-30 runtime data guard follow-up
- Fixed an unsafe Peace Charm lookup during enemy construction: the spawn path now checks that InGameImpl exists, the charm database is available, and the active charm record resolves before applying its damage multiplier. If runtime charm data is unavailable, the enemy still spawns without the bonus and a warning is logged. This is a defensive fallback, not balance tuning.
- Added a source-level regression assertion for the guarded lookup. Unity compile/runtime remains unverified.
- Commits: `ba59de2` (WaveManager guard), `e62d1fb` (test).
- Validation is awaiting GitHub Actions for the current branch head; no APK/build was attempted in this change.
- Completion remains approximately **10%**: no campaign/endless content, Unity migration, or playable build has been verified.


## 2026-12-01 campaign-boundary safeguard
- Review found that `Profile.GoToNextWave` advanced and unlocked the next story index even when it exceeded the selected mode's `maxBaseWave` or the next WaveSchema record/scene was missing. With only 10 authored waves, a victory on Wave 10 could select phantom Wave 11.
- Changed progression to record completion first, then advance only when the configured campaign boundary and next wave data (including scene) are valid. At the current final authored wave, the completed wave remains selected/replayable and the method logs a clear warning; this is a stopgap, not an end-campaign UI or endless unlock.
- Added two source-level regression assertions for the configured boundary and record/scene validation order. Unity compilation and runtime progression remain unverified.
- Commits: `4f13ab4` (Profile), `bf22668` (tests).
- CI is running on this change. Android build is still license-gated; no APK.


## 2026-12-01 validation result
- Latest head `4ea26d1`: GitHub Actions passed **20 source-level regression tests** and static wave/data audit **0 errors / 16 warnings**. [Validation run](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/46641660656)
- The first validation run on the code commit failed because one existing source assertion still expected the old `WaveSchema nextWaveData = ...` declaration. The test was updated for the new guarded lookup and the final run passed; no gameplay code rollback was needed.
- Android workflow completed with an explicit notice and skipped Unity compilation and APK upload because `UNITY_LICENSE` is absent. [Android run](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/46641650872)
- These are Python source assertions and text-schema checks only. Unity import/compile, in-game progression, Android APK and device testing remain unverified.


## 2026-12-01 endless-transition correction
- Follow-up review of `WaveManager.GetWaveData` confirmed that the intended single-player progression continues past `maxBaseWave` into endless records; the earlier hard stop would have blocked that transition if endless data were later restored.
- Refined `Profile.GoToNextWave`: base story records remain bounded by `maxBaseWave`, but post-campaign advancement is allowed only if the endless table exists, the bonus interval is positive, a boss table exists when a boss is scheduled, and the selected record's index/scene match the expected entry. With the current missing tables, Wave 10 remains selected/replayable. This prevents silently falling back to Wave 10 while preserving a future endless continuation.
- Replaced the progression assertions with three checks for story/endless boundary behavior and expected record selection. Validation is pending; source-level tests do not prove runtime save behavior.


## 2026-12-01 final progression/CI follow-up
- Refined the progression guard to preserve the intended transition into endless after `maxBaseWave`: endless continuation now requires a non-empty normal endless table, a positive boss interval, and a non-empty boss table on scheduled boss levels. Null/empty table references are checked before querying record counts. The loaded record index and scene are verified to prevent the existing lookup fallback from selecting the final story record silently.
- Final head `4ab4069`: **21 source-level tests passed**, data audit **0 errors / 16 warnings** (10 story waves, 188 commands / 171 spawns). [Validation run](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/46642170570)
- Two earlier runs failed on outdated progression test assertions; the tests were updated to reflect the revised endless-aware guard. Final CI is green. These tests are still source assertions, not a Unity compile/runtime test.
- Android CI completed with its license notice and skipped Unity build/APK artifact because `UNITY_LICENSE` is absent. [Android run](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/46642152967)
- Security cleanup PR #2 remains open; the signing-keystore file is still present on the default branch. Do not use it; owner should merge cleanup and rotate/revoke if the key was used. Git history still requires separate remediation.


## 2026-12-01 save migration/endless availability follow-up
- Further review found `PostLoadSyncing` still auto-selected `maxBaseWave + 1` after the final story completion, and `ValidateWaveIndex` reset an out-of-range save to Wave 1 when endless tables were missing. That would make the currently incomplete data set select a ghost endless wave or lose the user's last story-wave selection.
- Refactored progression validation into `TryGetNextWaveForProgression` and reused it for post-load transition and victory progression. It checks story record keys, endless/boss table availability, boss cadence, expected record index, and scene. With no endless table, saves beyond the authored boundary clamp to the final story record rather than reset to Wave 1.
- Added source-level regression coverage for post-load, progression, table checks, record/scene validation and save clamping.
- Final head `b87b946`: **22 source assertions passed**, static data audit **0 errors / 16 warnings** (10 story waves, 188 commands / 171 spawns). [Validation run](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/46642734778)
- Two CI attempts failed while updating the source test matcher; the matcher was corrected and the final run passed. No gameplay code was rolled back. Android workflow again skipped Unity/APK because no license is configured. [Android run](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/46642724420)
- These checks remain source-text assertions; Unity compilation, save/runtime behavior, and device gameplay are not verified.

## 2026-12-02 corruption-swap preload safety and repository security cleanup
- Hardened `InGameImpl.InitializeWaveManager`: corruption helper-to-enemy preload now tolerates a missing table/array, null or malformed swap records, empty helper/enemy keys, and null selected/adhoc helper lists. Valid enemy IDs are added only once. This prevents a malformed optional swap row from aborting scene initialization; it does not invent swap mappings or alter enemy stats.
- Added a regression assertion for the corruption preload path.
- Validation on head `621da4138fe6cd7065be6dac0fbae38af56cb60b`: **23 source-level regression tests passed**; static audit **0 errors / 16 warnings** (10 story waves, 10 command tables, 188 commands / 171 spawns, 13 enemy IDs, 1 active hero). [Validation run](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/46875404580).
- Android workflow completed but skipped both Unity build and APK upload because `UNITY_LICENSE` is not configured. [Android run](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/46875404658). No APK, Unity import/compile, runtime, or device gameplay is claimed.
- Merged security PR [#2](https://github.com/dhy8y/SvZ2-Kaizen/pull/2) to the default branch (squash commit `d1997b32a5c85e3e70c88b4fa04d8e3af4bb0d56`). The tracked Android keystore is now absent from the default-branch tip and local signing-file ignore rules are present. **The key remains in older Git history**; rotate/revoke it if used and coordinate history cleanup. Credential-like third-party integration settings remain in the public DataBundle pending owner-side rotation and a feature-impact review.
- Commits on this feature branch: `5f24bbf` (preload guard) and `621da41` (regression test).
- No story/endless content or balance values were changed. Completion estimate remains 10%; campaign data, endless tables, reward handling, Unity migration/build verification, and device gameplay remain outstanding.
- After PR #2 merged, synchronized this feature branch with the new `master` head using merge commit [`05e83da`](https://github.com/dhy8y/SvZ2-Kaizen/commit/05e83dab3bdb4593f09489ff4ab74150266bcb63). The merge carries the current `.gitignore`, the owner's credential-remediation note and the canonical signing-key note; the keystore remains absent from the feature-branch tree. PR #1 is mergeable again (GitHub reports `mergeable=true`; required checks remain separate).
- Revalidation of pre-merge head `bf91850` passed **23 tests / 0 data-audit errors / 16 warnings**. [Run](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/46875536673). Android workflow skipped Unity/APK because no license secret is configured. [Run](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/46875536695).
- Re-verified the public reference `main` directly: `WaveSchema.txt` blob `d5e8bb1df3750b3755760fdbfe7058295593fb2e` contains 50 normal `Waves`, 9 `EndlessWaves`, and 3 `EndlessWaves_Boss` records—not 90 normal waves in the current snapshot. Original `WaveCommandSchema.cs` is the legacy four-field model, unlike Kaizen's typed spawn/delay/gate schema. Details: [endless adaptation notes](endless-adaptation-notes.md). No incompatible records were copied.
- Final head for this run, `e4e9119`: **23 source-level tests passed; static audit 0 errors / 16 warnings** (10 story waves, 188 commands / 171 spawns). [Final validation](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/46876034744). Android workflow again skipped Unity build and artifact upload because the license secret is absent. [Android run](https://github.com/dhy8y/SvZ2-Kaizen/actions/runs/46876026848).


## 2026-12-03 reward wiring audit
- Re-read the live Kaizen `PlayModeSchema.txt`, `WaveSchema.txt`, `WaveRewardSchema.txt` and the current `WaveManager.AddSpecialRewardsToCollectables` implementation on `chatgpt/unity-2022-migration`.
- The classic play mode still points at missing `EndlessWaves` and `EndlessWaves_Boss` tables, with `maxBaseWave = 10` and a boss interval of 10. The shipped Kaizen `WaveSchema.txt` contains only the ten authored `Waves` records.
- All ten current story wave records have an empty `rewards` field. The reward table nevertheless contains named records for waves 1, 3, 5, 10, 15, 20, 30, 40, 50, a daily challenge, and an endless boss. Consequently, those reward records are currently unreferenced by the ten authored wave records; their presence alone does not grant them.
- Runtime reward collection currently grants only copper coins and pachinko balls. The other fields (revive, power, luck, friendship, wealth, haste, peace, tea and sushi) remain commented out/unsupported. The reward audit warning is therefore substantive, not just cosmetic.
- No reward IDs were attached to waves and no reward amounts were changed: the existing data does not establish which records the author intended to assign to each current wave, and several rewards describe waves beyond the available campaign. Assigning them would invent progression/balance.
- Next safe implementation step is to recover/verify the intended reward-to-wave mapping and the correct present/unlock APIs before enabling additional reward fields. Until then, preserve the current empty references and explicitly report that wave rewards are not wired.
- No Unity compile/runtime test or APK was produced in this run; the audit is based on the checked-in text data and source.


## 2026-12-04 win-settlement null-safety follow-up
- Re-inspected the current branch source rather than relying on prior summaries. Found a remaining null dereference in `InGameImpl.RegisterWin()`: after conditionally granting wave rewards, it unconditionally called `WeakGlobalInstance<CollectableManager>.Instance.BankAllResources()`. If the manager was unavailable, the win coroutine could throw before `ProfileData.GoToNextWave()`, leaving progression unadvanced.
- Changed `RegisterWin()` to cache and null-check the collectable manager, log a warning when banking cannot occur, and still execute the campaign progression call exactly once. Existing reward banking behavior is unchanged when the manager exists; this does not invent or alter reward amounts.
- Added a source-level regression test in `scripts/test_wave_manager_safety.py` that asserts the null guard, banking call, warning, and progression ordering. The existing CI workflow runs this test script.
- Validation in this run: source inspection and exact-block replacement checks passed. GitHub Actions result for the new head is pending/not yet observed; no local Unity compile, runtime test, or APK is claimed.
- Commits: `1ebefbb` (win settlement guard), `bce7bc5` (regression test).
- Remaining: reward/present processing is still intentionally commented out; current wave reward fields are blank on the ten authored waves. Do not activate those fields or assign reward records without author-supported mapping and gameplay review.


## 2026-12-05 source reinspection and regression-test discovery
- Re-read the current branch's actual `PlayModeSchema.txt`, `WaveSchema.txt`, `WaveRewardSchema.txt`, `Profile.cs`, README, and existing safety test script. Classic mode explicitly references `EndlessWaves` and `EndlessWaves_Boss`, but Kaizen's WaveSchema contains only `[Waves]` and ten authored story records. All ten story records have blank `rewards` fields; reward table entries therefore remain unassigned and were not wired speculatively.
- README confirms the author's planned 100-wave story ending with Shuten Dōji and a separate endless continuation; it also explicitly says the mod is not yet ready for playable builds. This is design intent, not evidence that missing authored story records exist.
- Found a Python test-suite defect: `WaveManagerSpawnSafetyTests` was declared twice. The second class declaration shadowed the first class object, silently dropping its `RegisterWin` regression test from unittest discovery. Removed the duplicate declaration so all methods now belong to one class. Commit: `4a6a972`.
- No gameplay data or reward values changed. No Unity compile/runtime/APK claim. The source-level tests still require a fresh CI run after this commit.
- Next safe work: run CI, then add a dedicated static assertion that classic play-mode wave table references resolve (and fail clearly while the two endless tables are absent); continue reward-path/API tracing before changing reward assignments.


## 2026-12-06 endless progression index correction
- Re-inspected the current Profile and WaveManager endless selection code. Both used the absolute campaign wave number to select endless table records, even though endless record indices are local to the continuation after `maxBaseWave`. This skipped the first normal endless record (wave 11 selected record 2) and selected boss record 2 for the first boss slot (wave 20 with interval 10).
- Corrected both paths to calculate `endlessStep = waveIndex - maxBaseWave`. Boss slots now start at boss record 1; normal-wave indexing excludes completed boss slots, so the first post-story wave maps to normal record 1 and wave 20 maps to boss record 1. Subsequent records wrap within their respective tables.
- Added source-level regression assertions for both Profile validation and WaveManager selection. These tests are intended for the existing license-free CI; no Unity compilation/runtime claim is made. CI status is pending at this log update.
- Files: `Profile.cs`, `WaveManager.cs`, `scripts/test_wave_manager_safety.py`, this log, and `docs/endless-adaptation-notes.md`.
- Commits: `6987690` Profile progression indexing; `6ebdbf3` WaveManager selection; `e8b871e` regression tests.
- Endless tables remain absent, so the corrected selection cannot yet be exercised with real bundle records. No wave data, rewards, enemy IDs, or balance values were invented or changed. Unity 2022.3 and Android APK remain unverified/blocked by the missing legitimate Unity license.
- Overall estimate remains **10%**: this repairs a latent bug in the future endless path but does not supply the missing modes or campaign content.

- Follow-up CI on corrected test commit `f6c2d33`: the source-level regression step and authored-wave/reference validation step both completed successfully. The preceding run on `e8b871e` failed because the new test selected the first `GetWaveData` overload rather than the indexed `(int, WaveType)` overload; the test now anchors to that exact signature. At the last status check the workflow was still in post-checkout cleanup, so no Unity/runtime validation is implied.


## 2026-12-07 reward-reference audit precision
- Re-inspected the live feature-branch tree and confirmed the current head before editing: the classic play mode still names `EndlessWaves` and `EndlessWaves_Boss`, while the English `WaveSchema.txt` contains only the ten authored `[Waves]` records. The C# `PlayModeSchema` supports all three table references; this is missing bundle data, not a missing C# field.
- Tightened `scripts/validate_kaizen_data.py` so it explicitly reports the exact story-wave IDs with blank `rewards` fields, separately from the unused reward-table definitions. This makes the distinction actionable without guessing reward mappings or changing balance. Commit: `e9191988b8c768af146cc44b79cd6f0a590869b0`.
- Existing mode-reference validation already warns when configured endless tables are absent; existing command validation checks direct enemy IDs and schema command types. No campaign, endless, boss, enemy, scene, or reward data was fabricated or modified.
- Validation is awaiting the GitHub Actions run for this commit. No Unity import/compile, runtime playtest, or APK is claimed.
- Remaining blockers: only 10/100 authored story records exist; no compatible, source-backed Kaizen endless/boss command set; reward IDs are not assigned to current story waves and non-coin/pachinko reward types remain unprocessed; Unity project still targets 2017.4.40f1 and the Android workflow skips build without a legitimate Unity license.
- Completion estimate remains 10%; this is a validator clarity improvement, not a playable-content milestone.


## 2026-12-08 collectable initialization hardening
- Inspected `CollectableManager` construction against `CharmsDatabase`, `CharmSchema`, and the current English `CharmSchema.txt`. The constructor unconditionally dereferenced `Singleton<CharmsDatabase>.Instance["wealth"]`; the database can legitimately contain no records before DataBundle initialization, and the indexer returns null when the `wealth` record is missing. Either case could throw before collectables are initialized and prevent gameplay startup.
- Added a guarded lookup. When the Wealth record exists, the constructor continues using its configured magnet range and speeds unchanged. If unavailable, it falls back to the exact authored current Wealth values (range 6, minimum pull speed 1, maximum pull speed 5) and logs a warning. This preserves current default auto-collection behavior without changing balance.
- Added a source-level regression assertion for the missing-database/missing-record fallback.
- Commits: `0c9ea7e` (CollectableManager), `4decd6d` (regression test).
- Validation in this run: source inspection and patch application only. A fresh CI run has not yet been observed; no Unity compilation, gameplay verification, or APK is claimed.
- No reward mapping, wave records, enemy IDs, or endless data were invented or changed. Completion estimate remains **10%**; this is startup hardening, not campaign or playable-build completion.

- CI follow-up: run #225 failed at Python parse time because the new test assertion over-escaped quotes around the C# indexer expression; the C# change itself had not reached test execution. Corrected the Python assertion to use a single-quoted literal in commit `1884d2e`. A fresh run is required; the earlier run is a confirmed failure, not a pass.

- Second CI check (push run #228) executed the suite and found the new regression helper was searching for a method with a return type, but C# constructors have none. Updated the test to isolate the constructor between its signature and the following `Update()` method in commit `88076fd`. The C# fallback is not implicated by this test-helper failure; a new run is still required to establish a pass.

- Final corrected validation: push run #230 for `88076fd` completed successfully. Both the source regression suite (including the new CollectableManager fallback assertion) and the authored-wave/reference validator passed; post-job cleanup also completed. This is static/source validation only, not a Unity compile or playtest.

## 2026-12-09 collectable resource-schema failure hardening
- Re-inspected the live CollectableManager constructor and ResourceSchema.txt. Found a concrete startup failure: when DataBundleUtils.InitializeRecords<ResourceSchema>("Resources") returns null, the constructor logged an error and immediately called ToDictionary on the null array. A duplicate enum key could also throw during dictionary construction. ForceSpawnResourceType parsed arbitrary strings and indexed the dictionary directly, so an invalid/missing resource type could throw during enemy-death reward handling.
- Changed CollectableManager to replace a failed resource load with an empty array, build its lookup defensively (skip null records and duplicate types with warnings), and safely ignore invalid or unavailable forced resource types. SpawnResources now exits cleanly when no resource records or Profile are available. Valid five-record current resource data retains the existing paths and values.
- Added two source-level regression tests covering null/duplicate resource data and missing forced-resource lookup.
- Commits: e184a2d (runtime guard), b9dd895 (tests), f0ccc6e (test delimiter correction).
- Validation in this run: repository source and schema inspected; patch and tests committed. A fresh CI run has not yet been observed. No Unity compile, runtime playtest, or Android APK is claimed.
- Still blocked: 10 authored story waves only; no Kaizen-format endless or endless-boss tables; story reward references remain blank and present/potion handling remains commented out; Unity project remains 2017.4.40f1 and Unity 2022.3 import/build is unverified. Android build requires a legitimate Unity license configured privately. Existing committed signing material should remain treated as compromised and rotated if used.
- Overall completion estimate remains 10%. This prevents malformed resource data from crashing startup/reward spawning; it does not add campaign or endless content.

- CI follow-up for commit 87e9c54: data validation run #242 completed its regression and authored-data validation steps successfully. Android run #134 completed successfully only because Unity build and APK upload were skipped after the license-secret check; no APK artifact was produced. This is not a Unity build result.
