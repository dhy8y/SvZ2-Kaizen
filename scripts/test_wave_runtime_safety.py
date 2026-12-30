#!/usr/bin/env python3
"""Static regression checks for safe wave command execution.

These checks do not replace Unity compilation or play-mode tests.
"""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WAVE_SCHEMA = (ROOT / "Assets/Scripts/Assembly-CSharp/WaveSchema.cs").read_text(encoding="utf-8")
WAVE_MANAGER = (ROOT / "Assets/Scripts/Assembly-CSharp/WaveManager.cs").read_text(encoding="utf-8")
SPAWN_MANAGER = (ROOT / "Assets/Scripts/Assembly-CSharp/WaveSpawnManager.cs").read_text(encoding="utf-8")


class WaveRuntimeSafetyTests(unittest.TestCase):
    def test_legacy_group_enemy_is_typed_spawn(self):
        self.assertIn("waveCommandSchema.type = WaveCommandSchema.Type.Spawn;", WAVE_SCHEMA)
        self.assertIn("waveCommandSchema.count = 1;", WAVE_SCHEMA)

    def test_legacy_wait_is_typed_delay_and_uses_invariant_parse(self):
        self.assertIn("command.type = WaveCommandSchema.Type.Delay;", WAVE_SCHEMA)
        self.assertIn("CultureInfo.InvariantCulture", WAVE_SCHEMA)
        self.assertIn("command.duration = minimum + (maximum - minimum) * 0.5f;", WAVE_SCHEMA)

    def test_boss_alert_maps_to_existing_banner(self):
        self.assertIn('command.banner = "Boss";', WAVE_SCHEMA)
        self.assertIn("case WaveCommandSchema.Type.Banner:", WAVE_MANAGER)

    def test_missing_enemy_does_not_inflate_wave_completion_total(self):
        self.assertIn("string.IsNullOrEmpty(enemy) || !Singleton<EnemiesDatabase>.Instance.Contains(enemy)", WAVE_MANAGER)
        self.assertIn("mTotalNumEnemies += (mNextCommand.count > 1) ? mNextCommand.count : 1;", WAVE_MANAGER)

    def test_spawn_queue_never_inserts_null_character(self):
        self.assertIn("if (enemy != null)", SPAWN_MANAGER)
        self.assertIn("AddCharacter(enemy);", SPAWN_MANAGER)


if __name__ == "__main__":
    unittest.main()
