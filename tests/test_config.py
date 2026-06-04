import json
import tempfile
import unittest
from pathlib import Path

from time_remind.config import AppConfig, load_config, save_config


class ConfigTests(unittest.TestCase):
    def test_missing_config_uses_defaults(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "config.json"

            config = load_config(config_path)

        self.assertEqual(config.interval_minutes, 35)

    def test_saved_interval_loads(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "config.json"

            save_config(AppConfig(interval_minutes=12), config_path)
            config = load_config(config_path)

        self.assertEqual(config.interval_minutes, 12)

    def test_invalid_config_falls_back_to_default(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            config_path = Path(temp_dir) / "config.json"
            config_path.write_text(json.dumps({"interval_minutes": -1}), encoding="utf-8")

            config = load_config(config_path)

        self.assertEqual(config.interval_minutes, 35)


if __name__ == "__main__":
    unittest.main()
