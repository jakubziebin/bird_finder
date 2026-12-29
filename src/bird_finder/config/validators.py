from collections.abc import Mapping
from typing import Any

from bird_finder.errors.config import ConfigurationError


def validate_if_settings_configured_properly(
    settings: Mapping[str, str],
    required: tuple[str, ...],
) -> None:
    missing_or_empty = [key for key in required if not settings.get(key, "").strip()]
    if missing_or_empty:
        raise ConfigurationError(
            f"Missing or empty required settings: {', '.join(missing_or_empty)}"
        )


def validate_pin(pin: Any) -> None:
    try:
        pin = int(pin)
    except (ValueError, TypeError) as exc:
        raise ConfigurationError("GPIO_PIN number must be an integer") from exc

    if pin < 0:
        raise ConfigurationError("GPIO_PIN number cannot be negative")


def validate_bird_api_url(url: str) -> None:
    from urllib.parse import urlparse

    parsed_url = urlparse(url)
    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        raise ConfigurationError("API_URL must be a valid HTTP or HTTPS address")
