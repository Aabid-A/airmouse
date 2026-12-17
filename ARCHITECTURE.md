# Architecture

Where things go in this project. Agents read it while building (`code-structure`
skill); reviewers hold the diff to it. Keep it to one screen. Decisions and
their reasons live in `docs/adr/`.

## Stack

Python 3.12, managed with uv. MediaPipe's HandLandmarker (Tasks API, model vendored
in `src/airmouse/assets/`) tracks the Hand; OpenCV reads the camera and shows the
Preview; Quartz (pyobjc) posts the mouse events on macOS. pytest, ruff, pyright
(strict on `src`). No database, no network.

## Where things go

One frame flows camera -> frame -> tracker -> controller -> output. The cursor path
runs on a worker thread and publishes a Snapshot that the Preview draws on the main
thread (ADR 0004).

- `cli.py`, `app.py`: the command and the live Preview loop; wiring only.
- `camera.py`, `tracker.py`, `output.py`, `window.py`, `permissions.py`: adapters for
  the camera, MediaPipe, Quartz, the OpenCV window and macOS permissions. Each sits
  behind a small interface so tests use fakes.
- `pipeline.py`: the worker thread, the latest-value slot and shutdown.
- `controller.py`: Hand frames in, state and cursor commands out. The decisions live here.
- `gestures.py`, `filter.py`, `mapping.py`, `scroll.py`, `displays.py`, `frame.py`:
  pure logic (gestures, the One Euro filter, control modes, scroll motion, display
  geometry, frame preparation). No I/O; they import on Linux.
- `renderer.py`: state in, Preview image out; pure, so it is snapshot-tested.
- `config.py`: defaults in code, then the TOML file, then CLI overrides.
- `tests/` mirrors `src/`; `tests/hands.py` and `tests/anatomy.py` build synthetic Hands.

## Owners

One maintainer (the owner) reviews everything; `.github/CODEOWNERS` names no one yet.
