import sys
import threading

from dotenv import load_dotenv

from bird_finder.config import ConfigurationError, load_settings
from bird_finder.workflow import TriggerCoordinator, process_visit


def main() -> None:
    load_dotenv()
    try:
        settings = load_settings()
    except ConfigurationError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc

    try:
        import RPi.GPIO as GPIO
    except ImportError as exc:
        print(
            "RPi.GPIO package is not installed. "
            "Please install the python3-rpi.gpio package.",
            file=sys.stderr,
        )
        raise SystemExit(2) from exc

    coordinator = TriggerCoordinator(lambda: process_visit(settings))
    event_registered = False

    GPIO.setmode(GPIO.BCM)
    GPIO.setup(
        settings.gpio_pin,
        GPIO.IN,
        pull_up_down=GPIO.PUD_UP,
    )
    try:
        GPIO.add_event_detect(
            settings.gpio_pin,
            GPIO.FALLING,
            callback=lambda _channel: coordinator.trigger(),
        )
        event_registered = True
        print(
            f"Waiting for beam break (LOW) on BCM GPIO"
            f"{settings.gpio_pin}. Ctrl+C stops the program."
        )
        if not GPIO.input(settings.gpio_pin):
            coordinator.trigger()

        threading.Event().wait()
    except KeyboardInterrupt:
        print("\nStopping listening; waiting for processing to complete.")
    finally:
        if event_registered:
            GPIO.remove_event_detect(settings.gpio_pin)
        GPIO.cleanup(settings.gpio_pin)
        coordinator.wait()
        