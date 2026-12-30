#!/usr/bin/env python3
"""Static regression checks for the legacy wave-command adapter.

These checks protect the source-level contract only. They do not replace Unity
compilation or play-mode tests.
"""
from pathlib import Path
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "Assets/Scripts/Assembly-CSharp/WaveSchema.cs"


class LegacyWaveCommandBridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = SOURCE.read_text(encoding="utf-8")

    def test_expanded_group_enemies_become_spawn_commands(self):
        self.assertIn("waveCommandSchema.type = WaveCommandSchema.Type.Spawn;", self.source)
        self.assertIn("waveCommandSchema.count = 1;", self.source)

    def test_legacy_waits_become_delay_commands(self):
        self.assertIn("command.type = WaveCommandSchema.Type.Delay;", self.source)
        self.assertIn("command.duration = minimum + (maximum - minimum) * 0.5f;", self.source)

    def test_boss_alert_maps_to_existing_banner_command(self):
        self.assertIn('command.banner = "Boss";', self.source)
        self.assertIn("WaveCommandSchema.Type.Banner", self.source)

    def test_numeric_parsing_is_locale_independent(self):
        self.assertIn("CultureInfo.InvariantCulture", self.source)
        self.assertIn("NumberStyles.Float", self.source)


if __name__ == "__main__":
    unittest.main()
