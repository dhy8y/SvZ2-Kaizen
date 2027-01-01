#!/usr/bin/env python3
"""Static regression checks for explicit wave-delay sequencing.

Run from the repository root with: python3 scripts/test_wave_delay_barrier.py
These checks verify source structure; they do not replace Unity compilation or play-mode tests.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPAWN = (ROOT / "Assets/Scripts/Assembly-CSharp/WaveSpawnManager.cs").read_text(encoding="utf-8")
MANAGER = (ROOT / "Assets/Scripts/Assembly-CSharp/WaveManager.cs").read_text(encoding="utf-8")


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    require("private Timer mExplicitDelayTimer = new Timer();" in SPAWN,
            "explicit delay needs an independent timer")
    require("public bool IsExplicitDelayActive" in SPAWN,
            "WaveManager needs to observe the explicit-delay barrier")
    require("mExplicitDelayTimer.Update();" in SPAWN,
            "explicit delay timer must advance")
    require("mExplicitDelayTimer.Set(safeDuration);" in SPAWN,
            "DelaySpawn must start the barrier timer")
    require("mQueueTimer.IncreaseBy(safeDuration);" in SPAWN,
            "existing inter-group queue timing must remain intact")
    barrier = MANAGER.find("if (mWaveSpawnManager.IsExplicitDelayActive) return;")
    next_command = MANAGER.find("if (mNextCommand == null) return;", barrier)
    health_gate = MANAGER.find("bool isEnemyHealthSufficientlyDepleted", next_command)
    require(barrier >= 0 and next_command > barrier and health_gate > next_command,
            "delay barrier must run before command and health-threshold advancement")
    require("case WaveCommandSchema.Type.Delay:" in MANAGER and
            "mWaveSpawnManager.DelaySpawn(mNextCommand.duration);" in MANAGER,
            "existing Delay command dispatch must remain wired")
    print("7 wave-delay source regression checks passed")


if __name__ == "__main__":
    main()
