from collections.abc import Mapping
from dataclasses import dataclass
import os
from typing import Any, Final
from pathlib import Path
from urllib.parse import urlparse

from bird_finder.errors.config import ConfigurationError
from bird_finder.config.validators import (
    validate_if_settings_configured_properly,
    validate_pin,
    validate_bird_api_url,
)

REQUIRED_SETTINGS: Final[tuple[str, ...]] = (
    "API_URL",
    "FEEDER_ID",
    "GPIO_PIN",
    "CAPTURE_DIR",
)


@dataclass(frozen=True)
class Settings:
    api_url: str
    feeder_id: str
    gpio_pin: int
    capture_dir: Path


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    values = os.environ if env is None else env
    validate_if_settings_configured_properly(values, REQUIRED_SETTINGS)

    api_url = values["API_URL"].strip().rstrip("/")
    gpio_pin = values["GPIO_PIN"]

    validate_bird_api_url(api_url)
    validate_pin(gpio_pin)

    return Settings(
        api_url=api_url,
        feeder_id=values["FEEDER_ID"].strip(),
        gpio_pin=int(gpio_pin),
        capture_dir=Path(values["CAPTURE_DIR"]).expanduser(),
    )
