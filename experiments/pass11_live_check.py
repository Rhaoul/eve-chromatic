"""Run a synthetic visit through SDL2 and compare with archived PASS 11 traces."""

import argparse
import ctypes
import json
import os
from pathlib import Path

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

from pass11 import Keyboard, SHA, check, compare, load_record, run, synthetic, verify, write
from pass11_phase import Phase, guards


class SyntheticKeys(Keyboard):
    def __init__(self, kind):
        super().__init__()
        self.kind = kind
        check(self.sdl.SDL_GetCurrentVideoDriver() == b"dummy", "video driver")
        check(self.sdl.SDL_GetCurrentAudioDriver() == b"dummy", "audio driver")

    def poll(self, frame=None, rows=None):
        if frame is None:
            return super().poll()
        tick = 1 if frame == 0 else 2 + (frame - 1) // 6
        desired = synthetic(self.kind, tick, (frame - 1) % 6, rows)
        s = self.sdl
        if desired != self.down:
            event = s.SDL_Event()
            event.type = s.SDL_KEYDOWN if desired else s.SDL_KEYUP
            event.key.keysym.sym = s.SDLK_a
            check(s.SDL_PushEvent(ctypes.byref(event)) == 1, "SDL push")
        raw = super().poll()
        check(raw == desired, f"SDL input frame {frame}")
        return raw


def validate(folder, kind):
    verify()
    guards()
    reference = json.loads(Path("docs/reports/data/pass11/synthetic.json").read_bytes())[kind]
    number = reference["seed"]
    folder.mkdir(parents=True)
    write(
        folder / "session.json",
        dict(seed=number, condition=kind, rom=SHA, synthetic=True, fixed_phase=True),
    )
    run(
        folder / "direct",
        kind,
        number,
        "direct",
        live=True,
        keyboard_factory=lambda: SyntheticKeys(kind),
    )
    meta, direct = load_record(folder)
    check(meta["seed"] == number, "record")
    frames, rows, _, stats = direct
    if kind == "L":
        starts = [i for i, f in enumerate(frames) if f[0] and not frames[i - 1][0]]
        check(len(starts) == 100 and {(i - 1) % 6 for i in starts} == set(range(6)), "onsets")
        check(all(frames[i + 1][0] and not frames[i + 2][0] for i in starts), "width")
    elif kind == "R":
        check(
            bytes(r[133] for r in rows) == bytes(3) + bytes(int(r[32] >= 84) for r in rows[:-3]),
            "copy",
        )
    elif kind == "I":
        check([rows[i - 1][133] for i in (480, 481, 720, 721)] == [1, 0, 0, 1], "edges")
    results = {"direct": stats}
    for arm in ("S", "J"):
        replay = run(folder / arm, kind, number, arm, frames, phase_factory=Phase)
        results[arm] = compare(direct, replay, arm)
    verify()
    write(folder / "summary.json", {kind: results})
    fields = (
        "raw_sha256",
        "tape_sha256",
        "y_sha256",
        "initial_sha256",
        "trace_sha256",
        "sram_sha256",
        "after16_sha256",
        "save_tick",
        "audio_intervals",
    )
    for arm, record in results.items():
        for key in fields:
            check(record[key] == reference[arm][key], f"{kind} {arm} differs: {key}")
        check(record["phase"]["fixed_sha256"] == reference[arm]["trace_sha256"], "fixed digest")
    print(kind, stats["host"], flush=True)
    check(stats["host"]["passed"], "host timing or missing video/audio")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("kind", choices=list("LRI"))
    args = parser.parse_args()
    validate(args.out / args.kind, args.kind)
