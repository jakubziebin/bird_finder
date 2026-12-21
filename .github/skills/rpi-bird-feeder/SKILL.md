---
name: rpi-bird-feeder
description: Build and maintain the Raspberry Pi bird-feeder client that detects GPIO sensor events, captures bird photos, and uploads them to the Bird API.
---

# Raspberry Pi bird-feeder client

Use this skill when working on the Raspberry Pi application in this repository.
The intended flow is:

1. Wait for a configured sensor event on a Raspberry Pi GPIO pin.
2. Capture a photo with the Raspberry Pi camera.
3. Upload the photo to the Bird API and report the prediction or failure.

## Project conventions

- Implement the long-running sensor and capture workflow in Python. Use Bash
  only for simple setup or diagnostic commands.
- Inspect the current repository and its tests before changing code. Keep
  hardware access behind small, testable interfaces so most logic can be
  validated without a Raspberry Pi or camera.
- Do not assume a sensor model, GPIO pin numbering scheme, electrical
  characteristics, trigger edge, or debounce interval. Confirm these from
  project configuration or ask the user before choosing hardware-specific
  behavior.
- Keep runtime configuration outside source code. Read `API_URL`, `FEEDER_ID`,
  `GPIO_PIN`, and `CAPTURE_DIR` from environment configuration; use `.env.example`
  only for placeholder values. Never commit `.env`, credentials, or real device
  secrets.
- The current API does not require authentication. Do not invent or send an API
  token unless the API contract changes.
- Keep credentials and device configuration out of logs. Report useful errors
  without dumping environment variables or image contents.

## Bird API contract

- Build the prediction URL as
  `{API_URL}/api/v1/feeders/{FEEDER_ID}/predict`.
- Upload the captured image as multipart form data in the field named `file`.
- The API accepts JPEG, PNG, and WebP images up to 10 MB.
- A successful prediction response includes `visit_id` and `predictions`.
- A failed upload must not silently discard the captured image. Preserve it or
  make retry behavior explicit, and avoid sending the same capture repeatedly
  without a deliberate policy.

## Implementation and verification

- Keep the sensor listener responsive: avoid busy polling and do blocking
  camera/network work in a way that prevents GPIO events from being handled.
- Make duplicate-trigger behavior explicit (debounce and behavior while a
  capture/upload is in progress); don't silently invent a queue or drop policy.
- Use timeouts for network requests and surface non-success HTTP responses.
- Add focused tests for configuration, trigger handling, capture/upload
  coordination, and failures using mocked GPIO, camera, and HTTP boundaries.
- Run the repository's existing formatter, type checker, and tests after changes.
  Hardware-dependent checks must be identified as requiring a Raspberry Pi.
- Do not execute privileged GPIO setup, change system services, or deploy to a
  physical Raspberry Pi unless the user explicitly asks.
