#!/usr/bin/env python3
"""Source-level regression checks for guarded WaveManager spawn helpers.

These checks do not replace Unity compilation or gameplay tests. They protect
specific null/empty-pool and Random.Range boundary cases while Unity is blocked.
"""
from pathlib import Path
import re
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "Assets/Scripts/Assembly-CSharp/WaveManager.cs"
TEXT = SOURCE.read_text(encoding="utf-8")
SPAWN_SOURCE = Path(__file__).resolve().parents[1] / "Assets/Scripts/Assembly-CSharp/WaveSpawnManager.cs"
SPAWN_TEXT = SPAWN_SOURCE.read_text(encoding="utf-8")
IN_GAME_SOURCE = Path(__file__).resolve().parents[1] / "Assets/Scripts/Assembly-CSharp/InGameImpl.cs"
IN_GAME_TEXT = IN_GAME_SOURCE.read_text(encoding="utf-8")


def method_body(method_name, source_text=TEXT):
    match = re.search(r"\b(?:public|private|protected)\s+(?:static\s+)?[\w<>\[\]]+\s+" + re.escape(method_name) + r"\s*\([^)]*\)\s*\{", source_text)
    if not match:
        raise AssertionError(f"Method {method_name} was not found.")
    start = match.end() - 1
    depth = 0
    for index in range(start, len(source_text)):
        if source_text[index] == "{":
            depth += 1
        elif source_text[index] == "}":
            depth -= 1
            if depth == 0:
                return source_text[start:index + 1]
    raise AssertionError(f"Method {method_name} has unbalanced braces.")


class WaveManagerSpawnSafetyTests(unittest.TestCase):
    def test_win_registration_banks_when_available_and_always_advances(self):
        body = method_body("RegisterWin", IN_GAME_TEXT)
        self.assertIn("CollectableManager collectableManager = WeakGlobalInstance<CollectableManager>.Instance;", body)
        self.assertIn("if (collectableManager != null)", body)
        self.assertIn("collectableManager.BankAllResources();", body)
        self.assertIn("Cannot bank wave spoils", body)
        self.assertLess(body.index("if (collectableManager != null)"), body.index("ProfileData.GoToNextWave();"))
        self.assertEqual(body.count("ProfileData.GoToNextWave();"), 1)

    def test_random_enemy_pool_is_checked_and_last_item_is_reachable(self):
        body = method_body("SpawnRandomEnemy")
        self.assertRegex(body, r"mAllDifferentEnemies\s*==\s*null\s*\|\|\s*mAllDifferentEnemies\.Count\s*==\s*0")
        self.assertRegex(body, r"Random\.Range\(\s*0\s*,\s*mAllDifferentEnemies\.Count\s*\)")
        self.assertNotRegex(body, r"Random\.Range\(\s*0\s*,\s*mAllDifferentEnemies\.Count\s*-\s*1\s*\)")

    def test_empty_legendary_pool_falls_back(self):
        body = method_body("SpawnLegendaryStrikeEnemy")
        self.assertRegex(body, r"legendaryEnemies\s*!=\s*null\s*&&\s*legendaryEnemies\.Count\s*>\s*0")
        self.assertIn("SpawnRandomEnemy(position, spawnRange);", body)

    def test_extra_enemy_does_not_add_null_character(self):
        body = method_body("SpawnExtraEnemy")
        self.assertIn("string.IsNullOrEmpty(cmd)", body)
        null_guard = body.index("if (enemy == null)")
        add_character = body.index("AddCharacter(enemy)")
        self.assertLess(null_guard, add_character)
        self.assertIn("return;", body[null_guard:add_character])

    def test_failed_helper_replacement_preserves_helper(self):
        body = method_body("ReplaceHelperWithEnemy")
        null_guard = body.index("if (c == null)")
        destroy_helper = body.index("DestroyCharacter(h)")
        self.assertLess(null_guard, destroy_helper)
        self.assertIn("return;", body[null_guard:destroy_helper])

    def test_construct_enemy_checks_missing_spawn_area(self):
        body = method_body("ConstructEnemy")
        self.assertIn("if (mEnemiesSpawnArea == null)", body)
        self.assertLess(body.index("if (mEnemiesSpawnArea == null)"), body.index("mEnemiesSpawnArea.size.x"))
        self.assertIn("return null;", body)

    def test_enemy_construction_checks_character_data_and_manager(self):
        body = method_body("SpawnEnemy")
        self.assertIn("if (data == null)", body)
        self.assertIn("if (charactersManager == null)", body)
        self.assertLess(body.index("if (data == null)"), body.index("new Enemy(data"))

    def test_enemy_spawn_peace_charm_lookup_is_null_safe(self):
        body = method_body("SpawnEnemy")
        self.assertIn("InGameImpl inGame = WeakGlobalMonoBehavior<InGameImpl>.Instance;", body)
        self.assertIn("inGame != null && inGame.HasPeaceCharm()", body)
        self.assertIn("CharmsDatabase charmsDatabase = Singleton<CharmsDatabase>.Instance;", body)
        self.assertIn("charmsDatabase != null ? charmsDatabase[inGame.activeCharm] : null", body)
        self.assertIn("if (charmSchema != null)", body)
        self.assertIn("Peace charm damage bonus could not be applied", body)

    def test_spawn_queue_guards_missing_enemy_and_manager(self):
        body = method_body("QueueSpawns", SPAWN_TEXT)
        self.assertIn("if (command == null)", body)
        self.assertIn("DataBundleRecordKey.IsNullOrEmpty(command.enemy)", body)
        self.assertIn("if (waveManager == null)", body)
        self.assertIn("mQueueTimer.Set(command.maxDelaySeconds);", body)

    def test_wave_manager_handles_missing_wave_or_command_data(self):
        next_command = re.search(r"private WaveCommandSchema mNextCommand\s*\{(.*?)\n\t\}", TEXT, re.S)
        self.assertIsNotNone(next_command)
        self.assertIn("areCommandsDone", next_command.group(1))
        done = method_body("AnalyseWaveCommandsForStats")
        self.assertIn("waveRootData == null || waveRootData.Commands == null", done)
        self.assertIn("DataBundleRecordKey.IsNullOrEmpty(command.enemy)", done)
        self.assertIn("Skipping an invalid null wave command", TEXT)

    def test_helper_replacement_checks_manager_before_constructing_or_destroying(self):
        body = method_body("ReplaceHelperWithEnemy")
        manager_check = body.index("if (charactersManager == null)")
        construct = body.index("ConstructEnemyWithEffect")
        add_character = body.index("charactersManager.AddCharacter(c)")
        destroy_helper = body.index("charactersManager.DestroyCharacter(h)")
        self.assertLess(manager_check, construct)
        self.assertLess(add_character, destroy_helper)
        self.assertIn("helper will remain alive", body[manager_check:construct])

    def test_extra_spawn_checks_manager_before_registration(self):
        body = method_body("SpawnExtraEnemy")
        manager_check = body.index("if (charactersManager == null)")
        construct = body.index("ConstructEnemy(cmd")
        add_character = body.index("charactersManager.AddCharacter(enemy)")
        self.assertLess(manager_check, construct)
        self.assertLess(construct, add_character)

    def test_boss_spawn_guards_manager_and_keeps_count_nonnegative(self):
        body = method_body("Update")
        self.assertIn("charactersManager != null ? ConstructEnemy(specialBossName) : null", body)
        self.assertIn("charactersManager.AddCharacter(boss)", body)
        self.assertIn("Mathf.Max(0, mTotalNumEnemies - 1)", body)

    def test_wave_banner_skips_missing_runtime_managers(self):
        body = method_body("FlashBanner")
        self.assertIn("string.IsNullOrEmpty(banner)", body)
        self.assertIn("bannerManager == null || inGame == null", body)
        guard = body.index("if (bannerManager == null || inGame == null)")
        open_banner = body.index("bannerManager.OpenBanner")
        self.assertLess(guard, open_banner)
        self.assertIn("Cannot display wave banner", body[guard:open_banner])

    def test_spawn_queue_update_handles_missing_managers_before_add(self):
        update_anchor = SPAWN_TEXT.index("public bool IsSpawning")
        outer_update_start = SPAWN_TEXT.index("public void Update()", update_anchor)
        body = method_body("Update", SPAWN_TEXT[outer_update_start:])
        manager_check = body.index("else if (charactersManager == null")
        construct = body.index("currentWaveManager.ConstructEnemy")
        add_character = body.index("charactersManager.AddCharacter(enemy)")
        self.assertLess(manager_check, construct)
        self.assertLess(construct, add_character)
        self.assertIn("currentWaveManager == null", body)
        self.assertIn("Mathf.Max(0, currentWaveManager.totalEnemies - 1)", body)

    def test_wave_reward_grant_guards_data_profile_and_manager(self):
        body = method_body("AddSpecialRewardsToCollectables")
        self.assertIn("waveRootData == null || waveRootData.Rewards == null", body)
        self.assertIn("profile == null", body)
        manager_check = body.index("if (collectableManager == null)")
        grant = body.index("collectableManager.GiveResource")
        self.assertLess(manager_check, grant)
        self.assertIn("Cannot grant wave rewards", body[manager_check:grant])

    def test_helper_swap_handles_missing_or_invalid_swap_records(self):
        body = method_body("ReplaceHelperWithEnemy")
        self.assertIn("HelperEnemySwapSchema[] data = helperEnemySwaps;", body)
        self.assertIn("if (data == null || data.Length == 0)", body)
        self.assertIn("helperEnemySwapSchema == null", body)
        self.assertIn("DataBundleRecordKey.IsNullOrEmpty(helperEnemySwapSchema.helperSwapFrom)", body)
        self.assertIn("DataBundleRecordKey.IsNullOrEmpty(helperEnemySwapSchema.enemySwapTo)", body)

    def test_enemy_death_collectable_handles_missing_manager(self):
        body = method_body("SpawnExtraCollectable")
        self.assertIn("theEnemy == null || string.IsNullOrEmpty(collectableType)", body)
        manager_check = body.index("if (collectableManager == null)")
        spawn = body.index("ForceSpawnResourceType")
        self.assertLess(manager_check, spawn)
        self.assertIn("CollectableManager is unavailable", body[manager_check:spawn])


    def test_collectable_manager_uses_authored_magnet_defaults_without_wealth_data(self):
        source_path = Path(__file__).resolve().parents[1] / "Assets/Scripts/Assembly-CSharp/CollectableManager.cs"
        source = source_path.read_text(encoding="utf-8")
        constructor_start = source.index("public CollectableManager(")
        constructor_end = source.index("\n\tpublic void Update()", constructor_start)
        constructor = source[constructor_start:constructor_end]
        self.assertIn("Singleton<CharmsDatabase>.Exists", constructor)
        self.assertIn('charmsDatabase != null ? charmsDatabase["wealth"] : null', constructor)
        self.assertIn("magnetMaxDist = 6f;", constructor)
        self.assertIn("magnetMinSpeed = 1f;", constructor)
        self.assertIn("magnetMaxSpeed = 5f;", constructor)
        self.assertIn("Wealth charm data is unavailable", constructor)


    def test_collectable_manager_handles_missing_or_malformed_resource_schema(self):
        source_path = Path(__file__).resolve().parents[1] / "Assets/Scripts/Assembly-CSharp/CollectableManager.cs"
        source = source_path.read_text(encoding="utf-8")
        constructor_start = source.index("public CollectableManager(")
        constructor_end = source.index("\\n\\tpublic void Update()", constructor_start)
        constructor = source[constructor_start:constructor_end]
        self.assertIn("mResourceSchemas = new ResourceSchema[0];", constructor)
        self.assertIn("new Dictionary<ECollectableType, ResourceSchema>()", constructor)
        self.assertIn("if (resourceSchema == null)", constructor)
        self.assertIn("mResourceSchemaById.ContainsKey(resourceSchema.type)", constructor)
        self.assertNotIn("mResourceSchemas.ToDictionary", constructor)

    def test_forced_collectable_type_does_not_index_missing_resource(self):
        source_path = Path(__file__).resolve().parents[1] / "Assets/Scripts/Assembly-CSharp/CollectableManager.cs"
        source = source_path.read_text(encoding="utf-8")
        start = source.index("public void ForceSpawnResourceType(")
        end = source.index("\\n\\t// public void OpenPresents", start)
        body = source[start:end]
        self.assertIn("Enum.IsDefined(typeof(ECollectableType), dropTypeStr)", body)
        self.assertIn("mResourceSchemaById.TryGetValue(type, out resourceSchema)", body)
        self.assertLess(body.index("TryGetValue"), body.index("new Collectable("))


PROFILE_SOURCE = Path(__file__).resolve().parents[1] / "Assets/Scripts/Assembly-CSharp/Profile.cs"
PROFILE_TEXT = PROFILE_SOURCE.read_text(encoding="utf-8")


def profile_method_body(method_name):
    match = re.search(r"\b(?:public|private|protected)\s+[\w<>\[\]]+\s+" + re.escape(method_name) + r"\s*\([^)]*\)\s*\{", PROFILE_TEXT)
    if not match:
        raise AssertionError(f"Profile method {method_name} was not found.")
    start = match.end() - 1
    depth = 0
    for index in range(start, len(PROFILE_TEXT)):
        if PROFILE_TEXT[index] == "{":
            depth += 1
        elif PROFILE_TEXT[index] == "}":
            depth -= 1
            if depth == 0:
                return PROFILE_TEXT[start:index + 1]
    raise AssertionError(f"Profile method {method_name} has unbalanced braces.")


class ProfileProgressionSourceTests(unittest.TestCase):
    def test_postload_only_enters_endless_when_first_record_is_valid(self):
        body = profile_method_body("PostLoadSyncing")
        self.assertIn("int finalStoryWave = maxBaseWave;", body)
        validation = body.index("TryGetNextWaveForProgression(finalStoryWave + 1, modeData")
        advance = body.index("CurrentStoryWave = finalStoryWave + 1;")
        self.assertLess(validation, advance)
        self.assertIn("endless data is unavailable; keeping Wave", body)
        self.assertNotRegex(body, r"highestUnlockedWave\\s*==\\s*50")

    def test_go_to_next_wave_records_completion_but_requires_valid_next_data(self):
        body = profile_method_body("GoToNextWave")
        self.assertIn("int completedWave = CurrentStoryWave;", body)
        self.assertIn("int nextWaveIndex = completedWave + 1;", body)
        self.assertIn("TryGetNextWaveForProgression(nextWaveIndex, modeData, out nextWaveData)", body)
        completion = body.index("IncrementWaveCompletionCount(completedWave)")
        gate = body.index("if (canAdvance)")
        advance = body.index("CurrentStoryWave = nextWaveIndex;")
        self.assertLess(completion, gate)
        self.assertLess(gate, advance)
        self.assertIn("The completed wave remains selected and replayable", body)
        self.assertNotIn("CurrentStoryWave++;", body)

    def test_endless_record_selection_requires_tables_interval_and_boss_data(self):
        body = profile_method_body("TryGetNextWaveForProgression")
        endless = body.index("if (waveIndex > modeData.maxBaseWave)")
        normal_guard = body.index("endlessWaveCount <= 0", endless)
        boss_guard = body.index("isBossWave && endlessBossWaveCount <= 0", endless)
        lookup = body.index("WaveManager.GetWaveData(waveIndex, waveTypeToPlay)")
        self.assertLess(endless, normal_guard)
        self.assertLess(normal_guard, lookup)
        self.assertLess(boss_guard, lookup)
        self.assertIn("modeData.bonusWaveInterval <= 0", body)
        self.assertIn("string.IsNullOrEmpty(modeData.endlessWaves)", body)
        self.assertIn("string.IsNullOrEmpty(modeData.endlessBonusWaves)", body)
        self.assertIn("expectedRecordIndex = isBossWave", body)

    def test_next_wave_index_and_scene_are_validated(self):
        body = profile_method_body("TryGetNextWaveForProgression")
        lookup = body.index("WaveManager.GetWaveData(waveIndex, waveTypeToPlay)")
        validation = body.index("waveData.index == expectedRecordIndex")
        scene = body.index("!string.IsNullOrEmpty(waveData.scene)")
        self.assertLess(lookup, validation)
        self.assertLess(validation, scene)
        self.assertIn("waveData = null;", body)


    def test_wave_manager_uses_campaign_relative_endless_slots(self):
        signature = "public static WaveSchema GetWaveData(int waveId, WaveType waveType)"
        start = TEXT.index(signature)
        body_start = TEXT.index("{", start)
        depth = 0
        body_end = None
        for index in range(body_start, len(TEXT)):
            if TEXT[index] == "{":
                depth += 1
            elif TEXT[index] == "}":
                depth -= 1
                if depth == 0:
                    body_end = index + 1
                    break
        self.assertIsNotNone(body_end, "GetWaveData(int, WaveType) braces must balance")
        body = TEXT[body_start:body_end]
        self.assertIn("int endlessStep = num - selectedModeData.maxBaseWave;", body)
        self.assertIn("endlessStep % selectedModeData.bonusWaveInterval", body)
        self.assertIn("(bossSlot - 1) % endlessBossWaveCount + 1", body)
        self.assertIn("(endlessStep - 1 - completedBossSlots) % endlessWaveCount + 1", body)

    def test_missing_endless_tables_clamp_saved_wave_to_final_story_record(self):
        body = profile_method_body("ValidateWaveIndex")
        self.assertIn("if (!hasEndlessTable && modeData != null && runtime != null)", body)
        self.assertIn("index > modeData.maxBaseWave", body)
        self.assertIn("recordKeys.Contains(modeData.maxBaseWave.ToString())", body)
        clamp = body.index("index = modeData.maxBaseWave;")
        reset = body.index("index = 1;", clamp)
        self.assertLess(clamp, reset)


INGAME_SOURCE = Path(__file__).resolve().parents[1] / "Assets/Scripts/Assembly-CSharp/InGameImpl.cs"
INGAME_TEXT = INGAME_SOURCE.read_text(encoding="utf-8")


class InGameImplPreloadSafetyTests(unittest.TestCase):
    def test_corruption_preload_skips_missing_and_malformed_swap_records(self):
        body = method_body("InitializeWaveManager", INGAME_TEXT)
        self.assertIn("swapData != null ? swapData.Data : null", body)
        self.assertIn("swapSchemas == null || swapSchemas.Length == 0", body)
        self.assertIn("swapSchema == null", body)
        self.assertIn("DataBundleRecordKey.IsNullOrEmpty(swapSchema.helperSwapFrom)", body)
        self.assertIn("DataBundleRecordKey.IsNullOrEmpty(swapSchema.enemySwapTo)", body)
        self.assertIn("selectedHelpers != null && selectedHelpers.Contains(helperId)", body)
        self.assertIn("adhocHelpers != null && adhocHelpers.Contains(helperId)", body)
        self.assertIn("!allEnemyKeys.Contains(enemyId)", body)
        self.assertLess(body.index("if (swapSchema == null"), body.index("string helperId ="))

if __name__ == "__main__":
    unittest.main()
