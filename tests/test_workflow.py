import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from bird_finder.errors import BirdAPIError
from bird_finder.config import Settings
from bird_finder.workflow import TriggerCoordinator, process_visit


class ProcessVisitTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.settings = Settings(
            api_url="https://api.example.test",
            feeder_id="feeder-1",
            gpio_pin=23,
            capture_dir=Path(self.temp_dir.name),
        )

    def test_preserves_capture_when_upload_fails(self) -> None:
        captured: list[Path] = []

        def capture(path: Path) -> None:
            path.write_bytes(b"jpeg")
            captured.append(path)

        def upload(_settings: Settings, _path: Path):
            raise BirdAPIError("API niedostepne")

        with patch("builtins.print"):
            process_visit(self.settings, capture, upload)

        self.assertEqual(len(captured), 1)
        self.assertTrue(captured[0].is_file())
        self.assertEqual(captured[0].read_bytes(), b"jpeg")


class TriggerCoordinatorTests(unittest.TestCase):
    def test_ignores_triggers_while_processing(self) -> None:
        started = threading.Event()
        finish = threading.Event()
        calls: list[int] = []

        def process() -> None:
            calls.append(1)
            started.set()
            finish.wait(timeout=2)

        coordinator = TriggerCoordinator(process)
        coordinator.trigger()
        self.assertTrue(started.wait(timeout=1))
        with patch("builtins.print") as print_mock:
            coordinator.trigger()
        self.assertEqual(len(calls), 1)
        print_mock.assert_called_once()

        finish.set()
        coordinator.wait()


if __name__ == "__main__":
    unittest.main()
