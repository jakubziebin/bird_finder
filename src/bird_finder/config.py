from collections.abc import Mapping
from dataclasses import dataclass
import os
from pathlib import Path
from urllib.parse import urlparse


class ConfigurationError(ValueError):
    pass


@dataclass(frozen=True)
class Settings:
    api_url: str
    feeder_id: str
    gpio_pin: int
    capture_dir: Path


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    values = os.environ if env is None else env
    required = ("API_URL", "FEEDER_ID", "GPIO_PIN", "CAPTURE_DIR")
    missing = [key for key in required if not values.get(key, "").strip()]
    if missing:
        raise ConfigurationError(
            "Missing required settings: " + ", ".join(missing)
        )

    api_url = values["API_URL"].strip().rstrip("/")
    parsed_url = urlparse(api_url)
    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        raise ConfigurationError("API_URL must be a valid HTTP or HTTPS address")

    try:
        gpio_pin = int(values["GPIO_PIN"])
    except ValueError as exc:
        raise ConfigurationError("GPIO_PIN must be a BCM pin number") from exc
    if gpio_pin < 0:
        raise ConfigurationError("GPIO_PIN cannot be negative")

    return Settings(
        api_url=api_url,
        feeder_id=values["FEEDER_ID"].strip(),
        gpio_pin=gpio_pin,
        capture_dir=Path(values["CAPTURE_DIR"]).expanduser(),
    )
