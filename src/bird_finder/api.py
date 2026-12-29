from pathlib import Path
from typing import Any, Final
from urllib.parse import quote

from bird_finder.config import Settings
from bird_finder.errors import BirdAPIError

MAX_IMAGE_BYTES: Final[int] = 10_000_000


def upload_photo(settings: Settings, image_path: Path) -> dict[str, Any]:
    import requests

    if image_path.stat().st_size > MAX_IMAGE_BYTES:
        raise BirdAPIError("Image exceeds 10 MB limit for Bird API; file left on disk.")

    url = (
        f"{settings.api_url}/api/v1/feeders/"
        f"{quote(settings.feeder_id, safe='')}/predict"
    )

    try:
        with image_path.open("rb") as image:
            response = requests.post(
                url,
                files={"file": (image_path.name, image, "image/jpeg")},
                timeout=30,
            )
    except requests.RequestException as exc:
        raise BirdAPIError(
            "Failed to connect to Bird API; image left on disk."
        ) from exc

    if not 200 <= response.status_code < 300:
        raise BirdAPIError(
            f"Bird API returned HTTP {response.status_code}; image left on disk."
        )

    try:
        payload = response.json()
    except ValueError as exc:
        raise BirdAPIError(
            "Bird API returned invalid JSON; image left on disk."
        ) from exc

    if not isinstance(payload, dict) or not {
        "visit_id",
        "predictions",
    }.issubset(payload):
        raise BirdAPIError(
            "Bird API response does not contain visit_id and predictions; "
            "image left on disk."
        )

    return payload
