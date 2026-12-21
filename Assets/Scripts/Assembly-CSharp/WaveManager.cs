using System; 							// used
using System.Collections; 				// used
using System.Collections.Generic;		// used
using System.Runtime.CompilerServices; 	// used
using UnityEngine; 						// used

public class WaveManager : WeakGlobalInstance<WaveManager>
{
	public enum WaveType
	{
		Wave_SinglePlayer = 0,
		Wave_Bonus = 1,
		Wave_Multiplayer = 2,
		Wave_DailyChallenge = 3
	}

	public class WaveRecyclingMultipliers
	{
		public float enemiesHealth = 1f;

		public float enemiesDamages = 1f;

		public float drops = 1f;
	}

	public delegate void OnLegionCallback();

	private string specialBossName = string.Empty;

	private int mWaveIndex;

	private WaveType mWaveType;

	private List<float> mEnemyGateZPositions;
	private GameObject mEnemyGateGroup;
	private BoxCollider mEnemiesSpawnArea;

	public float rightConstraint;

	private float mZTarget;

	private WaveSchema waveRootData;

	private Dictionary<string, CharacterData> mCharacterDataPool = new Dictionary<string, CharacterData>();

	private DataBundleTableHandle<HelperEnemySwapSchema> mCorruptionSwapData;

	private DataBundleTableHandle<EnemySwapSchema> mDeathSwapData;

	private WaveRecyclingMultipliers mLevelMultipliers = new WaveRecyclingMultipliers();

	private WaveSpawnManager mWaveSpawnManager = new WaveSpawnManager();

	private int mNextCommandIndex;

	private WaveCommandSchema mNextCommand
	{
		get
		{
			return !areCommandsDone ? waveRootData.Commands[mNextCommandIndex] : null;
		}
	}

	public WaveCommandSchema NextCommand
	{
		get { return mNextCommand; }
	}

	private string mTutorial = string.Empty;

	private int mTotalNumEnemies;

	private int mSpawnedEnemiesSoFar;

	private int mEnemiesKilledSoFar;

	private List<string> mAllDifferentEnemies = new List<string>();

	private int mVillageArchersLevel;

	private int mBellLevel;

	public bool isDone
	{
		get { return areCommandsDone && specialBossName == string.Empty; }
	}

	public bool areCommandsDone
	{
		get
		{
			return waveRootData == null || waveRootData.Commands == null ||
				mNextCommandIndex >= waveRootData.Commands.Length;
		}
	}

	public bool isWaveComplete
	{
		get { return areCommandsDone && mEnemiesKilledSoFar >= mTotalNumEnemies; }
	}

	public WaveSchema Data
	{
		get { return waveRootData; }
	}

	public DataBundleRecordKey WaveRecordKey { get; private set; }

	public int totalEnemies
	{
		get { return mTotalNumEnemies; }
		set { mTotalNumEnemies = value; }
	}

	public int enemiesKilledSoFar
	{
		get { return mEnemiesKilledSoFar; }
	}

	public List<string> allDifferentEnemies
	{
		get { return mAllDifferentEnemies; }
	}

	public BoxCollider enemiesSpawnArea
	{
		get { return mEnemiesSpawnArea; }
	}

	public int waveLevel
	{
		get { return mWaveIndex; }
	}

	public string tutorial
	{
		get { return mTutorial; }
	}

	public WaveRecyclingMultipliers multipliers
	{
		get { return mLevelMultipliers; }
	}

	public int villageArchersLevel
	{
		get { return mVillageArchersLevel; }
	}

	public int bellLevel
	{
		get { return mBellLevel; }
	}

	public HelperEnemySwapSchema[] helperEnemySwaps
	{
		get { return mCorruptionSwapData.Data; }
	}

	private GameObject corruptionSpawnEffect { get; set; }

	private float mRemainingEnemyHealthPercent
	{
		get
		{
			if (WeakGlobalInstance<CharactersManager>.Instance == null) return 0f;
			return WeakGlobalInstance<CharactersManager>.Instance.remainingEnemyHealthPercent;
		}
	}

	public WaveManager(
		WaveType waveType,
		int waveIndex,
		List<float> enemyGateZPositions,
		GameObject enemyGateGroup,
		BoxCollider enemiesSpawnArea,
		float zTarget
	)
	{
		SetUniqueInstance(this);
		mWaveType = waveType;
		mWaveIndex = waveIndex;
		mEnemyGateZPositions = enemyGateZPositions;
		mEnemyGateGroup = enemyGateGroup;
		mEnemiesSpawnArea = enemiesSpawnArea;
		mZTarget = zTarget;

		LoadData();

		if (Singleton<Profile>.Instance.MultiplayerData.IsMultiplayerGameSessionActive())
		{
			int level = Singleton<Profile>.Instance.MultiplayerData.MultiplayerGameSessionData.defensiveBuffs[0];
			string text = SpecialBossName(level);
			if (text != string.Empty)
			{
				Singleton<EnemiesDatabase>.Instance.LoadInGameData(text);
				specialBossName = text;
			}
		}

		AnalyseWaveCommandsForStats();

		if (mEnemyGateGroup != null)
		{
			MoveGate(0);
		}
		mNextCommandIndex = 0;
		mEnemiesKilledSoFar = 0;

		HelperEnemySwapSchema[] swaps = helperEnemySwaps;
		if (swaps != null && swaps.Length > 0)
		{
			corruptionSpawnEffect = ResourceCache.GetCachedResource("FX/Corrupt", 1).Resource as GameObject;
		}
	}

	public void MoveGate(int index)
	{
		if (mEnemyGateGroup == null || mEnemyGateZPositions == null || mEnemyGateZPositions.Count == 0)
		{
			Debug.LogWarning("Cannot move the enemy gate: this stage has no configured RGatePosition markers.");
			return;
		}

		int safeIndex = Mathf.Clamp(index, 0, mEnemyGateZPositions.Count - 1);
		if (safeIndex != index)
		{
			Debug.LogWarning("Enemy gate position " + index + " is not configured in this stage. Using position " + safeIndex + " instead.");
		}

		mEnemyGateGroup.transform.position = new Vector3(
			mEnemyGateGroup.transform.position.x,
			mEnemyGateGroup.transform.position.y,
			mEnemyGateZPositions[safeIndex]
		);

		rightConstraint = mEnemyGateZPositions[safeIndex];
	}

	public static string SpecialBossName(int level)
	{
		string result = string.Empty;
		switch (level)
		{
		case 1:
			result = "oni";
			break;
		case 2:
			result = "jurogumo";
			break;
		case 3:
			result = "Shogun_SvZ2";
			break;
		}
		return result;
	}

	public void registerEnemyKilled(string enemyId)
	{
		mEnemiesKilledSoFar++;
		Singleton<Profile>.Instance.IncNumKillsOfEnemyType(enemyId);
	}

	public void AddSpecialRewardsToCollectables()
	{
		Profile profile = Singleton<Profile>.Instance;
		if (waveRootData == null || waveRootData.Rewards == null || profile == null ||
			!profile.GetIsWaveUnlocked(mWaveIndex))
			return;

		CollectableManager collectableManager = WeakGlobalInstance<CollectableManager>.Instance;
		if (collectableManager == null)
		{
			Debug.LogWarning("Cannot grant wave rewards: CollectableManager is unavailable.");
			return;
		}

		// [TODO] support all coin types
		collectableManager.GiveResource(ECollectableType.copperCoin, waveRootData.Rewards.coins);
		collectableManager.GiveResource(ECollectableType.pachinkoBall, waveRootData.Rewards.pachinkoBalls);
		// WeakGlobalInstance<CollectableManager>.Instance.GiveSpecificPresent("revivePotion", waveRootData.Rewards.revive);
		// WeakGlobalInstance<CollectableManager>.Instance.GiveSpecificPresent("power", waveRootData.Rewards.power);
		// WeakGlobalInstance<CollectableManager>.Instance.GiveSpecificPresent("luck", waveRootData.Rewards.luck);
		// WeakGlobalInstance<CollectableManager>.Instance.GiveSpecificPresent("friendship", waveRootData.Rewards.friendship);
		// WeakGlobalInstance<CollectableManager>.Instance.GiveSpecificPresent("wealth", waveRootData.Rewards.wealth);
		// WeakGlobalInstance<CollectableManager>.Instance.GiveSpecificPresent("haste", waveRootData.Rewards.haste);
		// WeakGlobalInstance<CollectableManager>.Instance.GiveSpecificPresent("peace", waveRootData.Rewards.peace);
		// WeakGlobalInstance<CollectableManager>.Instance.GiveSpecificPresent("healthPotion", waveRootData.Rewards.sushi);
		// WeakGlobalInstance<CollectableManager>.Instance.GiveSpecificPresent("leadershipPotion", waveRootData.Rewards.tea);
	}

	public static void LoadSceneForWave()
	{
		Singleton<Profile>.Instance.ClearBonusWaveData();
		WaveSchema waveData = GetWaveData(Singleton<Profile>.Instance.WaveToPlay, Singleton<Profile>.Instance.waveTypeToPlay);
		if (waveData == null || string.IsNullOrEmpty(waveData.scene))
		{
			Debug.LogError("Cannot launch the selected wave: its data or scene reference is unavailable.");
			return;
		}
		LoadingScreen.LoadLevel(waveData.scene);
	}

	public WaveSchema GetWaveData()
	{
		return GetWaveData(mWaveIndex, mWaveType);
	}

	public static WaveSchema GetWaveData(DataBundleRecordKey recordKey, SeededRandomizer randomizer)
	{
		return WaveSchema.Initialize(recordKey, randomizer);
	}

	public static WaveSchema GetWaveData(int waveId, WaveType waveType)
	{
		switch (waveType)
		{
		case WaveType.Wave_Multiplayer:
		{
			string recordTable = Singleton<PlayModesManager>.Instance.selectedModeData.waves.RecordTable;
			WaveSchema waveSchema2 = WaveSchema.Initialize(DataBundleRuntime.TableRecordKey(recordTable, waveId.ToString()));
			if (waveSchema2 == null)
			{
			}
			return waveSchema2;
		}
		case WaveType.Wave_DailyChallenge:
		{
			ProceduralWaveSchema dailyChallengeProceduralWaveSchema = Singleton<Profile>.Instance.dailyChallengeProceduralWaveSchema;
			if (dailyChallengeProceduralWaveSchema == null)
			{
				Debug.LogWarning("Daily challenge wave data has not been initialized.");
				return null;
			}
			WaveSchema cachedWaveSchema = dailyChallengeProceduralWaveSchema.CachedWaveSchema;
			if (cachedWaveSchema == null)
			{
				Debug.LogWarning("Daily challenge has no valid cached wave data.");
				return null;
			}
			return cachedWaveSchema;
		}
		default:
		{
			int num = waveId;
			while (num > 0)
			{
				WaveSchema waveSchema = null;
				switch (waveType)
				{
				case WaveType.Wave_SinglePlayer:
				{
					PlayModeSchema selectedModeData = Singleton<PlayModesManager>.Instance.selectedModeData;
					if (selectedModeData.maxBaseWave >= num)
					{
						waveSchema = WaveSchema.Initialize(DataBundleRuntime.TableRecordKey(selectedModeData.waves.RecordTable, num.ToString()));
						break;
					}
					SeededRandomizer randomizer = new SeededRandomizer(num);
					int endlessWaveCount = DataBundleRuntime.Instance.GetRecordTableLength(typeof(WaveSchema), selectedModeData.endlessWaves);
					int endlessBossWaveCount = DataBundleRuntime.Instance.GetRecordTableLength(typeof(WaveSchema), selectedModeData.endlessBonusWaves);

					// Kaizen currently ships without the endless tables referenced by
					// PlayModeSchema. Do not modulo by zero: fall back to the nearest
					// authored story wave until those tables are supplied.
					if (selectedModeData.bonusWaveInterval <= 0 || endlessWaveCount <= 0 ||
						(num % selectedModeData.bonusWaveInterval == 0 && endlessBossWaveCount <= 0))
					{
						Debug.LogError("Endless wave data is missing or invalid for play mode '" + selectedModeData.id + "'. Falling back to the previous authored wave.");
						num--;
						continue;
					}

					int endlessStep = num - selectedModeData.maxBaseWave;
					if (endlessStep % selectedModeData.bonusWaveInterval == 0)
					{
						int bossSlot = endlessStep / selectedModeData.bonusWaveInterval;
						int bossRecordIndex = (bossSlot - 1) % endlessBossWaveCount + 1;
						waveSchema = WaveSchema.Initialize(DataBundleRuntime.TableRecordKey(selectedModeData.endlessBonusWaves.RecordTable, bossRecordIndex.ToString()), randomizer);
					}
					else
					{
						// Boss slots are removed from the normal-wave sequence.
						int completedBossSlots = endlessStep / selectedModeData.bonusWaveInterval;
						int normalRecordIndex = (endlessStep - 1 - completedBossSlots) % endlessWaveCount + 1;
						waveSchema = WaveSchema.Initialize(DataBundleRuntime.TableRecordKey(selectedModeData.endlessWaves.RecordTable, normalRecordIndex.ToString()), randomizer);
					}
					break;
				}
				}
				if (waveSchema == null)
				{
					num--;
					continue;
				}
				return waveSchema;
			}
			return null;
		}
		}
	}

	public DataBundleTableHandle<HelperEnemySwapSchema> GetHelperSwapData()
	{
		if (mCorruptionSwapData == null)
		{
			mCorruptionSwapData = new DataBundleTableHandle<HelperEnemySwapSchema>("CorruptionSwap");
		}
		return mCorruptionSwapData;
	}

	public DataBundleTableHandle<EnemySwapSchema> GetDeathSwapData()
	{
		if (mDeathSwapData == null)
		{
			mDeathSwapData = new DataBundleTableHandle<EnemySwapSchema>("OnDeathSwaps");
		}
		return mDeathSwapData;
	}

	public void ReplaceHelperWithEnemy(Helper h)
	{
		if (h == null || h.health <= 0f)
		{
			return;
		}
		string text = null;
		HelperEnemySwapSchema[] data = helperEnemySwaps;
		if (data == null || data.Length == 0)
		{
			Debug.LogWarning("Unable to replace helper '" + h.id + "': corruption swap data is unavailable.");
			return;
		}
		foreach (HelperEnemySwapSchema helperEnemySwapSchema in data)
		{
			if (helperEnemySwapSchema == null ||
				DataBundleRecordKey.IsNullOrEmpty(helperEnemySwapSchema.helperSwapFrom) ||
				DataBundleRecordKey.IsNullOrEmpty(helperEnemySwapSchema.enemySwapTo))
			{
				continue;
			}
			if (helperEnemySwapSchema.helperSwapFrom.Key == h.id)
			{
				text = helperEnemySwapSchema.enemySwapTo.Key;
				break;
			}
		}
		if (!string.IsNullOrEmpty(text))
		{
			CharactersManager charactersManager = WeakGlobalInstance<CharactersManager>.Instance;
			if (charactersManager == null)
			{
				Debug.LogWarning("Unable to replace helper '" + h.id + "': CharactersManager is unavailable. The helper will remain alive.");
				return;
			}

			Enemy c = ConstructEnemyWithEffect(text, 0f, h.transform.position, true, corruptionSpawnEffect);
			if (c == null)
			{
				Debug.LogWarning("Unable to replace helper '" + h.id + "' with enemy '" + text + "'. The helper will remain alive.");
				return;
			}
			charactersManager.AddCharacter(c);
			charactersManager.DestroyCharacter(h);
		}
	}

	private void LoadData()
	{
		waveRootData = GetWaveData();
		GetHelperSwapData();
		if (waveRootData == null)
		{
			Debug.LogError("WaveManager could not load wave data for wave " + mWaveIndex + ". The wave will be treated as empty.");
			mTutorial = string.Empty;
			return;
		}

		string recordTable = Singleton<PlayModesManager>.Instance.selectedModeData.waves.RecordTable;
		WaveRecordKey = DataBundleRuntime.TableRecordKey(recordTable, waveRootData.index.ToString());
		Singleton<PlayStatistics>.Instance.data.shouldShowRateMeDialog = waveRootData.showRateMe;
		Singleton<PlayStatistics>.Instance.data.shouldAwardMysteryBox = waveRootData.awardMysteryBox;
		mTutorial = waveRootData.tutorial;
		if (!DataBundleRecordKey.IsNullOrEmpty(waveRootData.BossEnemy))
		{
			specialBossName = waveRootData.BossEnemy.Key;
		}
		mVillageArchersLevel = waveRootData.villageArchers;
		mBellLevel = waveRootData.bell;
		LoadLevelMultipliers();
	}

	private void LoadLevelMultipliers()
	{
		if (Singleton<Profile>.Instance.IsInDailyChallenge || Singleton<Profile>.Instance.IsInMultiplayerWave)
		{
			return;
		}
		PlayModeSchema selectedModeData = Singleton<PlayModesManager>.Instance.selectedModeData;
		if (mWaveIndex <= selectedModeData.maxBaseWave)
		{
			int num = Singleton<Profile>.Instance.GetWaveCompletionCount(mWaveIndex);
			if (Singleton<Profile>.Instance.HasWaveBeenCompleted(mWaveIndex))
			{
				float @float = Singleton<Config>.Instance.data.GetFloat(TextDBSchema.ChildKey("waveLevelMultipliers", "enemiesHealth"));
				float float2 = Singleton<Config>.Instance.data.GetFloat(TextDBSchema.ChildKey("waveLevelMultipliers", "enemiesDamages"));
				float float3 = Singleton<Config>.Instance.data.GetFloat(TextDBSchema.ChildKey("waveLevelMultipliers", "drops"));
				mLevelMultipliers.enemiesHealth = CalcMultiplier(@float, num - 1);
				mLevelMultipliers.enemiesDamages = CalcMultiplier(float2, num - 1);
				mLevelMultipliers.drops = CalcMultiplier(float3, num - 1);
			}
		}
		else
		{
			int times = mWaveIndex - selectedModeData.maxBaseWave;
			float float4 = Singleton<Config>.Instance.data.GetFloat(TextDBSchema.ChildKey("waveLevelMultipliersEndless", "enemiesHealth"));
			float float5 = Singleton<Config>.Instance.data.GetFloat(TextDBSchema.ChildKey("waveLevelMultipliersEndless", "enemiesDamages"));
			float float6 = Singleton<Config>.Instance.data.GetFloat(TextDBSchema.ChildKey("waveLevelMultipliersEndless", "drops"));
			mLevelMultipliers.enemiesHealth = CalcMultiplier(float4, times);
			mLevelMultipliers.enemiesDamages = CalcMultiplier(float5, times);
			mLevelMultipliers.drops = CalcMultiplier(float6, times);
		}
	}

	public void SpawnRandomEnemy(Vector3 position, float spawnRange)
	{
		if (mAllDifferentEnemies == null || mAllDifferentEnemies.Count == 0)
		{
			Debug.LogWarning("Cannot spawn a random enemy: this wave has no valid enemy pool.");
			return;
		}

		// Random.Range's integer upper bound is exclusive. Using Count includes
		// the final enemy in the pool (the old Count - 1 skipped it).
		int index = UnityEngine.Random.Range(0, mAllDifferentEnemies.Count);
		SpawnExtraEnemy(mAllDifferentEnemies[index], position, spawnRange);
	}

	public void SpawnLegendaryStrikeEnemy(Vector3 position, float spawnRange)
	{
		InGameImpl inGame = WeakGlobalMonoBehavior<InGameImpl>.Instance;
		List<string> legendaryEnemies = inGame != null ? inGame.LegendaryStrikeEnemies : null;
		if (legendaryEnemies != null && legendaryEnemies.Count > 0)
		{
			int index = UnityEngine.Random.Range(0, legendaryEnemies.Count);
			SpawnExtraEnemy(legendaryEnemies[index], position, spawnRange);
		}
		else
		{
			SpawnRandomEnemy(position, spawnRange);
		}
	}

	public void SpawnExtraEnemy(string cmd, Vector3 position, float spawnRange)
	{
		if (string.IsNullOrEmpty(cmd) || mAllDifferentEnemies == null)
		{
			return;
		}

		bool flag = false;
		foreach (string mAllDifferentEnemy in mAllDifferentEnemies)
		{
			if (string.Compare(mAllDifferentEnemy, cmd, true) == 0)
			{
				flag = true;
				break;
			}
		}
		if (flag)
		{
			CharactersManager charactersManager = WeakGlobalInstance<CharactersManager>.Instance;
			if (charactersManager == null)
			{
				Debug.LogWarning("Unable to spawn extra enemy '" + cmd + "': CharactersManager is unavailable.");
				return;
			}

			Enemy enemy = ConstructEnemy(cmd, spawnRange, position, true);
			if (enemy == null)
			{
				Debug.LogWarning("Unable to construct extra enemy '" + cmd + "'. It was skipped.");
				return;
			}
			charactersManager.AddCharacter(enemy);
		}
	}

	public void Update()
	{
		if (isWaveComplete) return;

		mWaveSpawnManager.Update();

		// An explicit Delay is a hard barrier: simultaneous and health-threshold
		// conditions must not advance the following command until it expires.
		if (mWaveSpawnManager.IsExplicitDelayActive) return;

		// Bosses are held until every regular spawn queue has finished.
		if (areCommandsDone && !mWaveSpawnManager.IsSpawning && !string.IsNullOrEmpty(specialBossName))
		{
			CharactersManager charactersManager = WeakGlobalInstance<CharactersManager>.Instance;
			Enemy boss = charactersManager != null ? ConstructEnemy(specialBossName) : null;
			if (boss != null)
			{
				charactersManager.AddCharacter(boss);
				FlashBanner("Boss");
			}
			else
			{
				Debug.LogError("Unable to spawn wave boss '" + specialBossName + "'. Check EnemySchema, resources, and CharactersManager.");
				mTotalNumEnemies = Mathf.Max(0, mTotalNumEnemies - 1);
			}
			specialBossName = string.Empty;
		}

		if (areCommandsDone) return;
		if (mNextCommand == null)
		{
			Debug.LogWarning("Skipping an invalid null wave command in wave " + mWaveIndex + ".");
			mNextCommandIndex++;
			return;
		}

		bool isEnemyHealthSufficientlyDepleted =
			!mWaveSpawnManager.IsSpawning && mRemainingEnemyHealthPercent <= mNextCommand.spawnAtPercent;

		if (mWaveSpawnManager.IsNextGroupReady || mNextCommand.simultaneous || isEnemyHealthSufficientlyDepleted)
		{
			mWaveSpawnManager.ResetQueueTimer();

			switch (mNextCommand.type)
			{
			case WaveCommandSchema.Type.Spawn:
				mWaveSpawnManager.QueueSpawns(mNextCommand);
				break;
			case WaveCommandSchema.Type.Delay:
				mWaveSpawnManager.DelaySpawn(mNextCommand.duration);
				break;
			case WaveCommandSchema.Type.Banner:
				FlashBanner(mNextCommand.banner);
				break;
			case WaveCommandSchema.Type.MoveGate:
				MoveGate(mNextCommand.gatePosIndex);
				FlashBanner("Legion");
				break;
			default: break;
			}

			mNextCommandIndex++;
		}
	}

	private void FlashBanner(string banner)
	{
		if (string.IsNullOrEmpty(banner)) return;

		BannerManager bannerManager = WeakGlobalMonoBehavior<BannerManager>.Instance;
		InGameImpl inGame = WeakGlobalMonoBehavior<InGameImpl>.Instance;
		if (bannerManager == null || inGame == null)
		{
			Debug.LogWarning("Cannot display wave banner '" + banner + "': BannerManager or InGameImpl is unavailable.");
			return;
		}

		float duration = 5f * inGame.timeScalar;
		switch (banner)
		{
		case "Legion":
			bannerManager.OpenBanner(new BannerLegion(duration));
			break;
		case "Boss":
			bannerManager.OpenBanner(new BannerBoss(duration));
			break;
		}
	}

	public Enemy ConstructEnemy(string enemyId)
	{
		if (mEnemiesSpawnArea == null)
		{
			Debug.LogError("Cannot spawn enemy '" + enemyId + "': this stage has no enemiesSpawnArea collider.");
			return null;
		}
		if (!Singleton<EnemiesDatabase>.Instance.Contains(enemyId))
		{
			return null;
		}
		return ConstructEnemyWithEffect(enemyId, mEnemiesSpawnArea.size.x, mEnemiesSpawnArea.transform.position, false, null);
	}

	public Enemy ConstructEnemy(string enemyId, float sizeOfSpawnArea, Vector3 spawnPos, bool dynamicSpawn)
	{
		if (!Singleton<EnemiesDatabase>.Instance.Contains(enemyId))
		{
			return null;
		}
		return ConstructEnemyWithEffect(enemyId, sizeOfSpawnArea, spawnPos, dynamicSpawn, null);
	}

	private Enemy ConstructEnemyWithEffect(string enemyId, float sizeOfSpawnArea, Vector3 spawnPos, bool dynamicSpawn, GameObject effectToSpawn)
	{
		return SpawnEnemy(enemyId, GetCharacterData(enemyId), sizeOfSpawnArea, spawnPos, dynamicSpawn, effectToSpawn);
	}

	private Enemy SpawnEnemy(string uniqueId, CharacterData data, float sizeOfSpawnArea, Vector3 spawnPos, bool dynamicSpawn, GameObject effectToUse)
	{
		if (data == null)
		{
			Debug.LogError("Cannot spawn enemy '" + uniqueId + "': its CharacterData could not be loaded.");
			return null;
		}
		CharactersManager charactersManager = WeakGlobalInstance<CharactersManager>.Instance;
		if (charactersManager == null)
		{
			Debug.LogError("Cannot spawn enemy '" + uniqueId + "': CharactersManager is not initialized.");
			return null;
		}
		spawnPos.x = charactersManager.GetBestSpawnXPos(spawnPos, sizeOfSpawnArea, data.lanePref, true, data.isFlying, data.bowAttackRange > 0f);
		Enemy enemy = new Enemy(data, mZTarget, spawnPos, 1);
		data.Setup(enemy);
		enemy.maxHealth *= mLevelMultipliers.enemiesHealth;
		enemy.health = enemy.maxHealth;
		enemy.meleeDamage *= mLevelMultipliers.enemiesDamages;
		enemy.bowDamage *= mLevelMultipliers.enemiesDamages;
		InGameImpl inGame = WeakGlobalMonoBehavior<InGameImpl>.Instance;
		if (inGame != null && inGame.HasPeaceCharm())
		{
			CharmsDatabase charmsDatabase = Singleton<CharmsDatabase>.Instance;
			CharmSchema charmSchema = charmsDatabase != null ? charmsDatabase[inGame.activeCharm] : null;
			if (charmSchema != null)
			{
				enemy.meleeDamage *= charmSchema.multiplier;
				enemy.bowDamage *= charmSchema.multiplier;
			}
			else
			{
				Debug.LogWarning("Peace charm damage bonus could not be applied: charm data is unavailable.");
			}
		}
		enemy.SetupFromCharacterData(data);
		if (data.resourceDropAlways != string.Empty)
		{
			Character selfPtr = enemy;
			string resourceId = data.resourceDropAlways;
			enemy.onDeathEvent = (Action)Delegate.Combine(enemy.onDeathEvent, (Action)delegate
			{
				SpawnExtraCollectable(resourceId, selfPtr);
			});
		}
		if (effectToUse != null)
		{
			enemy.controller.SpawnEffectAtJoint(effectToUse, "body_effect", false);
		}
		else
		{
			SharedResourceLoader.SharedResource cachedResource = ResourceCache.GetCachedResource("Assets/Game/Resources/FX/DivineEnemy.prefab", 1);
			if (cachedResource != null)
			{
				enemy.controller.SpawnEffectAtJoint(cachedResource.Resource as GameObject, "body_effect", false);
			}
		}
		if (dynamicSpawn)
		{
			enemy.dynamicSpawn = true;
		}
		else
		{
			mSpawnedEnemiesSoFar++;
		}
		return enemy;
	}

	private void SpawnExtraCollectable(string collectableType, Character theEnemy)
	{
		if (theEnemy == null || string.IsNullOrEmpty(collectableType))
		{
			return;
		}
		CollectableManager collectableManager = WeakGlobalInstance<CollectableManager>.Instance;
		if (collectableManager == null)
		{
			Debug.LogWarning("Unable to spawn enemy death collectable '" + collectableType + "': CollectableManager is unavailable.");
			return;
		}
		collectableManager.ForceSpawnResourceType(collectableType, theEnemy.position);
	}

	private void AnalyseWaveCommandsForStats()
	{
		mTotalNumEnemies = 0;
		mAllDifferentEnemies.Clear();

		if (!string.IsNullOrEmpty(specialBossName))
		{
			mTotalNumEnemies++;
			if (Singleton<EnemiesDatabase>.Instance.Contains(specialBossName))
			{
				mAllDifferentEnemies.Add(specialBossName);
			}
		}

		if (waveRootData == null || waveRootData.Commands == null)
		{
			Debug.LogWarning("Wave has no command data; expected enemy count is zero.");
			return;
		}

		for (int i = 0; i < waveRootData.Commands.Length; i++)
		{
			var command = waveRootData.Commands[i];
			if (command == null)
			{
				Debug.LogWarning("Skipping null wave command at index " + i + " in wave " + mWaveIndex + ".");
				continue;
			}

			switch (command.type)
			{
			case WaveCommandSchema.Type.Spawn:
				if (DataBundleRecordKey.IsNullOrEmpty(command.enemy))
				{
					Debug.LogWarning("Skipping unsupported Spawn command without a direct enemy in wave " + mWaveIndex + ".");
				continue;
				}

				mTotalNumEnemies += (command.count > 1) ? command.count : 1;
				string enemy = command.enemy.Key;
				if (Singleton<EnemiesDatabase>.Instance.Contains(enemy) && !mAllDifferentEnemies.Exists((string element) => element == enemy))
				{
					mAllDifferentEnemies.Add(enemy);
				}
				break;
			default: break;
			}
		}
	}

	private CharacterData GetCharacterData(string id)
	{
		if (!mCharacterDataPool.ContainsKey(id))
		{
			mCharacterDataPool.Add(id, new CharacterData(id, 1));
		}
		return mCharacterDataPool[id];
	}

	public bool HasCorruptionEnemy()
	{
		return allDifferentEnemies.Find((string s) => s.Contains("Amanojaku")) != null;
	}

	public void UnloadData()
	{
		mCharacterDataPool.Clear();
		mCorruptionSwapData.Unload();
		waveRootData = null;
	}

	private static float CalcMultiplier(float mult, int times)
	{
		float num = mult;
		num -= 1f;
		num *= (float)times;
		return num + 1f;
	}
}
