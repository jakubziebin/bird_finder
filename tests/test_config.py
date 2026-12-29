import unittest
from pathlib import Path

from bird_finder.config import load_settings
from bird_finder.errors import ConfigurationError


class LoadSettingsTests(unittest.TestCase):
    def test_loads_required_settings(self) -> None:
        settings = load_settings(
            {
                "API_URL": "https://api.example.test/",
                "FEEDER_ID": "feeder-1",
                "GPIO_PIN": "23",
                "CAPTURE_DIR": "/tmp/bird-captures",
            }
        )

        self.assertEqual(settings.api_url, "https://api.example.test")
        self.assertEqual(settings.feeder_id, "feeder-1")
        self.assertEqual(settings.gpio_pin, 23)
        self.assertEqual(settings.capture_dir, Path("/tmp/bird-captures"))

    def test_reports_missing_settings(self) -> None:
        with self.assertRaisesRegex(ConfigurationError, "API_URL"):
            load_settings({})

    def test_rejects_blank_feeder_id_and_capture_dir(self) -> None:
        settings = {
            "API_URL": "https://api.example.test",
            "FEEDER_ID": "feeder-1",
            "GPIO_PIN": "23",
            "CAPTURE_DIR": "/tmp/bird-captures",
        }

        for key in ("FEEDER_ID", "CAPTURE_DIR"):
            with self.subTest(key=key):
                invalid_settings = settings.copy()
                invalid_settings[key] = "   "
                with self.assertRaisesRegex(ConfigurationError, key):
                    load_settings(invalid_settings)

    def test_rejects_non_numeric_gpio_pin(self) -> None:
        with self.assertRaisesRegex(ConfigurationError, "GPIO_PIN"):
            load_settings(
                {
                    "API_URL": "https://api.example.test",
                    "FEEDER_ID": "feeder-1",
                    "GPIO_PIN": "GPIO23",
                    "CAPTURE_DIR": "/tmp/bird-captures",
                }
            )


if __name__ == "__main__":
    unittest.main()
