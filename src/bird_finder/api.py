from pathlib import Path
from typing import Any
from urllib.parse import quote

from .config import Settings

MAX_IMAGE_BYTES = 10_000_000


class BirdApiError(RuntimeError):
    pass


def upload_photo(settings: Settings, image_path: Path) -> dict[str, Any]:
    import requests

    if image_path.stat().st_size > MAX_IMAGE_BYTES:
        raise BirdApiError(
            "Image exceeds 10 MB limit for Bird API; "
            "file left on disk."
        )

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
        raise BirdApiError(
            "Failed to connect to Bird API; image left on disk."
        ) from exc

    if not 200 <= response.status_code < 300:
        raise BirdApiError(
            f"Bird API returned HTTP {response.status_code}; "
            "image left on disk."
        )

    try:
        payload = response.json()
    except ValueError as exc:
        raise BirdApiError(
            "Bird API returned invalid JSON; image left on disk."
        ) from exc

    if not isinstance(payload, dict) or not {
        "visit_id",
        "predictions",
    }.issubset(payload):
        raise BirdApiError(
            "Bird API response does not contain visit_id and predictions; "
            "image left on disk."
        )

    return payload
