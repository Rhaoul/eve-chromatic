"""Host measurements for interactive fixed-phase capture, separate from emulated time."""

import csv
import time

from pass11 import FRAME_NS, N, check
from pass11_phase import Phase


def intervals(stamps, period):
    delta = sorted(b - a for a, b in zip(stamps, stamps[1:]))
    count = len(delta)
    target = count * period
    elapsed = stamps[-1] - stamps[0]
    return dict(
        count=count,
        elapsed_ns=elapsed,
        target_ns=target,
        minimum_ns=delta[0],
        median_ns=delta[count // 2],
        p99_ns=delta[(99 * count - 1) // 100],
        maximum_ns=delta[-1],
        outside_one_frame=sum(abs(d - period) > FRAME_NS for d in delta),
    )


class LivePhase(Phase):
    def __init__(self):
        super().__init__()
        self.stamps = []
        self.pcm_seen = False
        self.video_seen = False

    def sample(self, s, n, vb):
        self.stamps.append(time.perf_counter_ns() - s.epoch)
        super().sample(s, n, vb)
        if not self.pcm_seen:
            self.pcm_seen = bool(s.gb.sound.ndarray.any())
        if not self.video_seen:
            image = s.gb.screen.ndarray
            self.video_seen = bool((image != image[0, 0]).any())

    def host_report(self, folder):
        with (folder / "frames.csv").open() as f:
            inputs = [int(r["relative_ns"]) for r in csv.DictReader(f)]
        check(len(inputs) == 6 * N and len(self.stamps) == N, "host sample count")
        frames = intervals(inputs, FRAME_NS)
        ticks = intervals(self.stamps, 6 * FRAME_NS)
        passed = (
            min(frames["minimum_ns"], ticks["minimum_ns"]) > 0
            and abs(ticks["elapsed_ns"] - ticks["target_ns"]) * 100 <= ticks["target_ns"]
            and ticks["outside_one_frame"] * 100 <= ticks["count"]
            and self.pcm_seen
            and self.video_seen
        )
        return dict(
            frames=frames,
            ticks=ticks,
            passed=passed,
            pcm_seen=self.pcm_seen,
            video_seen=self.video_seen,
        )

    def archive(self, folder):
        super().archive(folder)
        with (folder / "host.csv").open("w") as log:
            log.write("tick,relative_ns\n")
            for n, t in enumerate(self.stamps, 1):
                log.write(f"{n},{t}\n")
