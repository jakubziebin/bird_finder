from pathlib import Path

from bird_finder.errors import CameraError


def capture_photo(destination: Path) -> None:
    try:
        from picamera2 import Picamera2
    except ImportError as exc:
        raise CameraError(
            "Picamera2 is not installed. Install the python3-picamera2 package "
            "on Raspberry Pi OS."
        ) from exc

    destination.parent.mkdir(parents=True, exist_ok=True)
    camera = Picamera2()
    started = False
    try:
        camera.configure(camera.create_still_configuration())
        camera.start()
        started = True
        camera.capture_file(str(destination))
    finally:
        try:
            if started:
                camera.stop()
        finally:
            camera.close()
