#!/usr/bin/env python3
"""Source regression checks for missing enemy definitions during wave spawning."""
from pathlib import Path
import unittest

SOURCE = Path(__file__).resolve().parents[1] / "Assets/Scripts/Assembly-CSharp/WaveSpawnManager.cs"


class WaveSpawnNullGuardTests(unittest.TestCase):
    def test_missing_enemy_is_not_added_to_character_manager(self):
        source = SOURCE.read_text(encoding="utf-8")
        construction = "var enemy = waveManager.ConstructEnemy(queueItem.enemy);"
        guard = "if (enemy != null)"
        insertion = "WeakGlobalInstance<CharactersManager>.Instance.AddCharacter(enemy);"

        self.assertIn(construction, source)
        self.assertIn(guard, source)
        self.assertIn(insertion, source)
        self.assertLess(source.index(construction), source.index(guard))
        self.assertLess(source.index(guard), source.index(insertion))

    def test_null_guard_is_local_to_dequeued_enemy_spawn(self):
        source = SOURCE.read_text(encoding="utf-8")
        start = source.index("var queueItem = spawnQueue.queue.Dequeue();")
        end = source.index("spawnQueue.timer.Set(queueItem.delay);", start)
        spawn_block = source[start:end]

        self.assertIn("if (enemy != null)", spawn_block)
        self.assertIn("AddCharacter(enemy)", spawn_block)


if __name__ == "__main__":
    unittest.main()
