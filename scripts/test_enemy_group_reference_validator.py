#!/usr/bin/env python3
"""Regression tests for validate_enemy_group_references.py."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("validate_enemy_group_references.py")
SPEC = importlib.util.spec_from_file_location("enemy_group_validator", SCRIPT)
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


class EnemyGroupReferenceValidatorTests(unittest.TestCase):
    def run_audit(self, enemy_text, group_text):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            enemy_file = root / "EnemySchema.txt"
            group_file = root / "EnemyGroupSchema.txt"
            enemy_file.write_text(enemy_text, encoding="utf-8")
            group_file.write_text(group_text, encoding="utf-8")
            old_enemy, old_group = VALIDATOR.ENEMY_SCHEMA, VALIDATOR.GROUP_SCHEMA
            VALIDATOR.ENEMY_SCHEMA, VALIDATOR.GROUP_SCHEMA = enemy_file, group_file
            try:
                from contextlib import redirect_stdout
                from io import StringIO
                output = StringIO()
                with redirect_stdout(output):
                    status = VALIDATOR.main()
                return status, output.getvalue()
            finally:
                VALIDATOR.ENEMY_SCHEMA, VALIDATOR.GROUP_SCHEMA = old_enemy, old_group

    def test_exact_active_reference_resolves(self):
        status, output = self.run_audit(
            "[Enemies]\n  OniSmall:\n    id = OniSmall\n",
            "[Group]\n  enemy = Enemies.OniSmall\n",
        )
        self.assertEqual(status, 0)
        self.assertIn("Unresolved exact references: 0", output)

    def test_missing_reference_is_reported_without_aliasing(self):
        status, output = self.run_audit(
            "[Enemies]\n  OniSmall:\n    id = OniSmall\n",
            "[Group]\n  enemy = Enemies.oni_small\n",
        )
        self.assertEqual(status, 0)
        self.assertIn("MISSING Enemies.oni_small", output)

    def test_comment_references_are_ignored(self):
        status, output = self.run_audit(
            "[Enemies]\n  OniSmall:\n",
            "[Group]\n  # enemy = Enemies.RemovedEnemy\n"
            "  enemy = Enemies.OniSmall\n",
        )
        self.assertEqual(status, 0)
        self.assertNotIn("RemovedEnemy", output)
        self.assertIn("Unresolved exact references: 0", output)

    def test_missing_enemy_table_is_an_error(self):
        status, output = self.run_audit(
            "[Helpers]\n  Ashigaru:\n",
            "[Group]\n  enemy = Enemies.OniSmall\n",
        )
        self.assertEqual(status, 2)
        self.assertIn("ERROR: missing [Enemies] table", output)


if __name__ == "__main__":
    unittest.main()
