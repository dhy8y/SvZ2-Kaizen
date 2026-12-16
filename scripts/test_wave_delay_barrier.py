#!/usr/bin/env python3
"""Source-level regression checks for explicit wave Delay command gating."""

from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPAWN_MANAGER = ROOT / "Assets/Scripts/Assembly-CSharp/WaveSpawnManager.cs"
WAVE_MANAGER = ROOT / "Assets/Scripts/Assembly-CSharp/WaveManager.cs"


class WaveDelayBarrierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spawn_source = SPAWN_MANAGER.read_text(encoding="utf-8")
        cls.wave_source = WAVE_MANAGER.read_text(encoding="utf-8")

    def test_explicit_delay_has_independent_timer(self):
        self.assertIn("private Timer mExplicitDelayTimer = new Timer();", self.spawn_source)
        self.assertIn("mExplicitDelayTimer.Update();", self.spawn_source)
        self.assertIn("mExplicitDelayTimer.Set(duration);", self.spawn_source)

    def test_delay_barrier_is_exposed(self):
        self.assertIn("public bool IsExplicitDelayActive", self.spawn_source)
        self.assertIn("get { return !mExplicitDelayTimer.IsDone; }", self.spawn_source)

    def test_wave_manager_checks_barrier_before_thresholds(self):
        barrier = "if (mWaveSpawnManager.IsExplicitDelayActive) return;"
        threshold = "bool isEnemyHealthSufficientlyDepleted"
        self.assertIn(barrier, self.wave_source)
        self.assertLess(self.wave_source.index(barrier), self.wave_source.index(threshold))

    def test_delay_command_remains_duration_driven(self):
        self.assertIn("mWaveSpawnManager.DelaySpawn(mNextCommand.duration);", self.wave_source)
        self.assertIn("mExplicitDelayTimer.Set(duration);", self.spawn_source)


if __name__ == "__main__":
    unittest.main()
