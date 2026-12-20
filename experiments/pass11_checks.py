"""Exercise PASS 11 capture guards with dummy SDL and a synthetic validation directory."""

import os
import json
from pathlib import Path
import sys
import tempfile

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

from pass11 import FRAME_NS, Keyboard, N, Session, check, compare, load_record, run, seed, verify
from pass11_live import LivePhase


def rejected(fn, expected, error=ValueError):
    try:
        fn()
    except error as exc:
        check(expected in str(exc), str(exc))
        return
    raise AssertionError(f"accepted: {expected}")


def test_keyboard():
    session = Session(seed(21005), interactive=True)
    try:
        kb = Keyboard()
        s = kb.sdl
        for _ in range(90):
            session.advance(kb.poll())
        check(len(session.rows) > 0, "SDL boot")
        event = s.SDL_Event()
        kb.events = lambda: [event]
        event.type = s.SDL_KEYDOWN
        event.key.keysym.sym = s.SDLK_RETURN
        check(not kb.poll(), "unexpected button")
        event.key.keysym.sym = s.SDLK_a
        check(kb.poll(), "A not detected")
        for _ in range(6):
            session.advance(kb.poll())
        event.type = s.SDL_KEYUP
        for _ in range(18):
            session.advance(kb.poll())
        check([r[133] for r in session.rows[-3:]] == [1, 1, 0], "A pulse")
        event.type = s.SDL_WINDOWEVENT
        event.window.event = s.SDL_WINDOWEVENT_FOCUS_LOST
        rejected(kb.poll, "focus lost", InterruptedError)
        event.type = s.SDL_KEYDOWN
        event.key.keysym.sym = s.SDLK_ESCAPE
        rejected(kb.poll, "external stop", InterruptedError)
    finally:
        session.gb.stop(save=False)


def test_replay(root):
    _, direct = load_record(root / "I")
    frames, rows, init, stats = direct
    for pos, expected in [(0, "S state tick 481"), (133, "S y tick 481")]:
        other = rows.copy()
        changed = bytearray(rows[480])
        changed[pos] ^= 1
        other[480] = bytes(changed)
        rejected(lambda: compare(direct, (frames, other, init, stats), "S"), expected)
    rejected(lambda: compare(direct, direct, "J"), "initial RNG")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        (path / "direct").mkdir()
        for name in (
            "session.json",
            "direct/result.json",
            "direct/initial.bin",
            "direct/frames.csv",
            "direct/trace.bin",
        ):
            (path / name).write_bytes((root / "I" / name).read_bytes())
        trace = path / "direct/trace.bin"
        data = trace.read_bytes()
        trace.write_bytes(bytes([data[0] ^ 1]) + data[1:])
        rejected(lambda: load_record(path), "record state")
        trace.write_bytes(data[:-1])
        rejected(lambda: load_record(path), "truncated record")
        trace.write_bytes(data)
        metadata = path / "session.json"
        metadata.write_text(json.dumps(dict(json.loads(metadata.read_bytes()), fixed_phase=True)))
        (path / "direct/fixed.bin").write_bytes(data[:-1])
        rejected(lambda: load_record(path), "fixed trace mismatch")


def test_abort():
    class Stop(Keyboard):
        def poll(self, frame=None, rows=None):
            if frame == 18:
                e = self.sdl.SDL_Event()
                e.type = self.sdl.SDL_KEYDOWN
                e.key.keysym.sym = self.sdl.SDLK_ESCAPE
                self.events = lambda: [e]
            return super().poll(frame, rows)

    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)
        rejected(
            lambda: run(path / "direct", "L", 21001, "direct", live=True, keyboard_factory=Stop),
            "external stop",
            InterruptedError,
        )
        rejected(lambda: load_record(path), "incomplete record")
        check((path / "direct/fixed.bin").stat().st_size == 3 * 148, "partial fixed capture")
        check(not (path / "direct/result.json").exists(), "unexpected completed record")


def test_host():
    phase = LivePhase()
    phase.pcm_seen = phase.video_seen = True
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "frames.csv").write_text(
            "relative_ns\n" + "".join(f"{i * FRAME_NS}\n" for i in range(6 * N))
        )
        phase.stamps = [i * 6 * FRAME_NS for i in range(N)]
        check(phase.host_report(root)["passed"], "ideal cadence")
        phase.stamps[-1] += 100 * FRAME_NS
        check(not phase.host_report(root)["passed"], "unnoticed duration error")
        phase.stamps = [(i * 6 + (i % 2) * 2) * FRAME_NS for i in range(N)]
        check(not phase.host_report(root)["passed"], "unnoticed jitter")


if __name__ == "__main__":
    verify()
    test_keyboard()
    test_abort()
    test_host()
    test_replay(Path(sys.argv[1]))
    print("PASS 11: SDL dummy, timing, interruptions and corrupted replay guards OK")
