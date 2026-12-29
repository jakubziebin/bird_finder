# Bird Finder Raspberry Pi Client

Listens for a break-beam sensor connected to BCM GPIO23 (physical pin 16). The
confirmed sensor configuration uses a pull-up, with a LOW signal when the beam
is broken. On a falling edge, the program takes a photo with the Raspberry Pi
camera and uploads it to the Bird API.

## Installation on Raspberry Pi

Install the system packages for GPIO and the camera:

```bash
sudo apt update
sudo apt remove python3-rpi.gpio
sudo apt install python3-rpi-lgpio python3-picamera2 python3-venv
```

`python3-rpi-lgpio` provides a compatible `RPi.GPIO` module using the gpiochip
interface. Do not install `python3-rpi.gpio` and `python3-rpi-lgpio` at the
same time.

From the project directory, create a virtual environment that can access
system packages, then install the application:

```bash
python3 -m venv --system-site-packages .venv
.venv/bin/pip install .
```

Copy the example configuration and fill in the API settings:

```bash
cp .env.example .env
nano .env
```

Set the real values for `API_URL`, `FEEDER_ID`, and `CAPTURE_DIR`. Do not
commit `.env` or secrets. `GPIO_PIN=23` uses BCM numbering.

Run the application:

```bash
.venv/bin/bird-finder
```

Photos are saved to `CAPTURE_DIR` and remain on disk even after a successful
upload. Failed uploads are reported; the program does not retry automatically,
so the same photo will not be sent repeatedly.

## Trigger behavior and diagnostics

The program reacts to a falling edge (HIGH -> LOW). If the beam is already
broken at startup, it takes a photo immediately. While a photo is being
captured or uploaded, further triggers are skipped and reported; there is no
queue or debounce delay. Press Ctrl+C to stop listening and let the current
operation finish.

To check input states independently, run:

```bash
python3 scripts/test_sensor.py --pull up
```

The script prints the initial state and every HIGH/LOW transition. Make sure
the sensor output does not apply more than 3.3 V to a GPIO pin.
