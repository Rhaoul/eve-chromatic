"""Exercise PASS 11 capture guards with dummy SDL and a synthetic validation directory."""

import os
from pathlib import Path
import sys
import tempfile

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

from pass11 import Keyboard, Session, check, compare, load_record, seed, verify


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


if __name__ == "__main__":
    verify()
    test_keyboard()
    test_replay(Path(sys.argv[1]))
    print("PASS 11: SDL dummy, interruptions and corrupted replay guards OK")
