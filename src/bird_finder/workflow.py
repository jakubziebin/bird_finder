import json
import threading
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Final

from bird_finder.api import upload_photo
from bird_finder.camera import capture_photo
from bird_finder.config import Settings
from bird_finder.errors import BirdAPIError, BirdFinderError

type Capture = Callable[[Path], None]
type Upload = Callable[[Settings, Path], dict[str, Any]]

DT_FORMAT: Final[str] = "%Y%m%d_%H%M%S_%f"


def process_visit(
    settings: Settings,
    capture: Capture = capture_photo,
    upload: Upload = upload_photo,
) -> None:
    settings.capture_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().astimezone().strftime(DT_FORMAT)
    image_path = settings.capture_dir / f"bird_{timestamp}.jpg"

    capture(image_path)
    try:
        result = upload(settings, image_path)
    except BirdAPIError as exc:
        print(f"Upload failed: {exc}")
        print(f"Image saved: {image_path}")
        return

    print(
        "Visit recognized: "
        + json.dumps(
            {
                "visit_id": result["visit_id"],
                "predictions": result["predictions"],
            },
            ensure_ascii=False,
        )
    )


class TriggerCoordinator:
    def __init__(self, process: Callable[[], None]) -> None:
        self._process = process
        self._lock = threading.Lock()
        self._thread: threading.Thread | None = None

    def trigger(self) -> None:
        if not self._lock.acquire(blocking=False):
            print("Trigger skipped: previous image is still being processed.")
            return

        self._thread = threading.Thread(target=self._run, daemon=False)
        try:
            self._thread.start()
        except RuntimeError:
            self._thread = None
            self._lock.release()
            raise

    def _run(self) -> None:
        try:
            self._process()
        except (OSError, RuntimeError, BirdFinderError) as exc:
            print(f"Trigger handling failed: {exc}")
        finally:
            self._lock.release()

    def wait(self) -> None:
        thread = self._thread
        if thread is not None:
            thread.join()
