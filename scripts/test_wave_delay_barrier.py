#!/usr/bin/env python3
"""Source-level regression checks for explicit wave delay sequencing.

These checks do not replace Unity compilation or play-mode timing tests.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPAWN = (ROOT / "Assets/Scripts/Assembly-CSharp/WaveSpawnManager.cs").read_text()
MANAGER = (ROOT / "Assets/Scripts/Assembly-CSharp/WaveManager.cs").read_text()

def require(condition, message):
    if not condition:
        raise AssertionError(message)

require("private Timer mExplicitDelayTimer = new Timer();" in SPAWN,
        "explicit delay must have an independent timer")
require("mExplicitDelayTimer.Update();" in SPAWN,
        "explicit delay timer must advance every frame")
require("public bool IsExplicitDelayActive" in SPAWN,
        "WaveManager needs an explicit-delay state")
require("mExplicitDelayTimer.Set(safeDuration);" in SPAWN,
        "DelaySpawn must start the independent timer")
require("mQueueTimer.IncreaseBy(safeDuration);" in SPAWN,
        "legacy queue-timer extension must be preserved")
barrier = MANAGER.find("if (mWaveSpawnManager.IsExplicitDelayActive) return;")
health = MANAGER.find("bool isEnemyHealthSufficientlyDepleted")
simultaneous = MANAGER.find("mNextCommand.simultaneous || isEnemyHealthSufficientlyDepleted")
require(barrier >= 0 and health > barrier and simultaneous > barrier,
        "delay barrier must precede health and simultaneous advancement")
require("case WaveCommandSchema.Type.Delay:" in MANAGER,
        "existing Delay dispatch must remain")
print("7 explicit-delay source invariants passed")
