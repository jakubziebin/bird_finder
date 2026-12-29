import sys
import threading
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from bird_finder.config import Settings
from bird_finder.main import main


class MainTests(unittest.TestCase):
    def test_triggers_for_blocked_start_and_falling_edge(self):
        gpio = types.ModuleType("RPi.GPIO")
        gpio.BCM = object()
        gpio.IN = object()
        gpio.PUD_UP = object()
        gpio.FALLING = object()
        gpio.input = MagicMock(return_value=0)
        rpi = types.ModuleType("RPi")
        rpi.GPIO = gpio
        gpio.setmode = MagicMock()
        gpio.setup = MagicMock()
        gpio.add_event_detect = MagicMock()
        gpio.remove_event_detect = MagicMock()
        gpio.cleanup = MagicMock()

        settings = Settings(
            api_url="https://api.example.test",
            feeder_id="feeder-1",
            gpio_pin=23,
            capture_dir=Path("captures"),
        )
        coordinator = MagicMock()
        wait_event = MagicMock()

        def fire_gpio_callback():
            callback = gpio.add_event_detect.call_args.kwargs["callback"]
            callback(23)
            raise KeyboardInterrupt

        wait_event.wait.side_effect = fire_gpio_callback
        with (
            patch("bird_finder.main.load_dotenv"),
            patch("bird_finder.main.load_settings", return_value=settings),
            patch(
                "bird_finder.main.TriggerCoordinator",
                return_value=coordinator,
            ),
            patch("bird_finder.main.threading.Event", return_value=wait_event),
            patch.dict(sys.modules, {"RPi": rpi, "RPi.GPIO": gpio}),
        ):
            main()

        gpio.setmode.assert_called_once_with(gpio.BCM)
        gpio.setup.assert_called_once_with(
            23, gpio.IN, pull_up_down=gpio.PUD_UP
        )
        gpio.add_event_detect.assert_called_once()
        self.assertEqual(
            gpio.add_event_detect.call_args.args[:2],
            (23, gpio.FALLING),
        )
        self.assertEqual(coordinator.trigger.call_count, 2)
        gpio.remove_event_detect.assert_called_once_with(23)
        gpio.cleanup.assert_called_once_with(23)


if __name__ == "__main__":
    unittest.main()
