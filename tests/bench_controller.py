"""Time the Controller's per-frame work, for the speed budget in factory.json ("perf").

Feeds a scripted 30 fps session (point, move, pinch, drag, release) through
`Controller.update` with an output that does nothing, and prints the 95th
percentile time per frame as JSON on the last line. The Hand tracker and the
camera are left out: this measures airmouse's own code on the cursor path.

    uv run python tests/bench_controller.py
"""

import json
import math
import time

from airmouse.config import Config
from airmouse.controller import Controller, State
from airmouse.gestures import Landmarks
from airmouse.mapping import make_cursor_path
from hands import open_hand, pinched, placed, pointing_hand

FRAME_S = 1 / 30
FRAMES = 3000
DISPLAY = (1600.0, 1000.0)


class NullOutput:
    """Counts what the Controller asks for, so the benchmark proves it drove the cursor."""

    def __init__(self) -> None:
        self.moves = 0
        self.presses = 0

    def move_cursor(self, x: float, y: float) -> None:
        self.moves += 1

    def press(self, x: float, y: float) -> None:
        self.presses += 1

    def drag_to(self, x: float, y: float) -> None: ...
    def release(self, x: float, y: float) -> None: ...
    def release_drag(self) -> None: ...
    def scroll(self, pixels: int) -> None: ...


def hand_at(frame: int) -> Landmarks:
    """A pointing Hand drifting in a slow circle, pinching for one second in every four."""
    angle = frame * FRAME_S
    hand = placed(pointing_hand(), dx=0.1 * math.cos(angle), dy=0.08 * math.sin(angle))
    return pinched(hand, 0.2 if frame % 120 < 30 else 1.3)


def main() -> None:
    config = Config()
    output = NullOutput()
    controller = Controller(
        config.timing,
        output,
        make_cursor_path(config, DISPLAY),
        config.open_palm,
        config.pinch,
    )
    now = 0.0
    for _ in range(45):  # an open palm makes it active, as a person would
        now += FRAME_S
        controller.update(now, open_hand())
    if controller.state is not State.ACTIVE:
        raise SystemExit("the Controller never became active, so nothing was measured")
    times: list[float] = []
    for frame in range(FRAMES):
        now += FRAME_S
        hand = hand_at(frame)
        start = time.perf_counter()
        controller.update(now, hand)
        times.append(time.perf_counter() - start)
    if output.moves < FRAMES // 2 or output.presses == 0:
        raise SystemExit(
            f"the Controller barely drove the cursor ({output.moves} moves, "
            f"{output.presses} presses), so the timing means little"
        )
    times.sort()
    p95 = times[int(len(times) * 0.95)] * 1000
    print(json.dumps({"p95_ms": round(p95, 4), "moves": output.moves, "presses": output.presses}))


if __name__ == "__main__":
    main()
