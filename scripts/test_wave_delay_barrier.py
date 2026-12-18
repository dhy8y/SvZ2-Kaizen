#!/usr/bin/env python3
"""Static regression checks for explicit wave-delay sequencing."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPAWN = (ROOT / "Assets/Scripts/Assembly-CSharp/WaveSpawnManager.cs").read_text()
MANAGER = (ROOT / "Assets/Scripts/Assembly-CSharp/WaveManager.cs").read_text()

class ExplicitWaveDelayTests(unittest.TestCase):
    def test_explicit_delay_has_independent_timer(self):
        self.assertIn("private Timer mExplicitDelayTimer = new Timer();", SPAWN)
        self.assertIn("get { return !mExplicitDelayTimer.IsDone; }", SPAWN)

    def test_explicit_delay_timer_ticks(self):
        self.assertIn("mExplicitDelayTimer.Update();", SPAWN)

    def test_delay_sets_non_negative_duration(self):
        self.assertIn("float safeDuration = Mathf.Max(0f, duration);", SPAWN)
        self.assertIn("mExplicitDelayTimer.Set(safeDuration);", SPAWN)

    def test_wave_manager_checks_barrier_before_threshold(self):
        update = MANAGER[MANAGER.index("public void Update()"):]
        barrier = update.index("if (mWaveSpawnManager.IsExplicitDelayActive) return;")
        threshold = update.index("bool isEnemyHealthSufficientlyDepleted")
        self.assertLess(barrier, threshold)

    def test_delay_command_still_dispatches(self):
        self.assertIn("case WaveCommandSchema.Type.Delay:", MANAGER)
        self.assertIn("mWaveSpawnManager.DelaySpawn(mNextCommand.duration);", MANAGER)

if __name__ == "__main__":
    unittest.main()
