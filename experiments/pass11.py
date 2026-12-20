"""PASS 11: record A per VBlank, audit state, replay and resume the frozen PASS 10 ROM."""

import argparse
from collections import Counter
import csv
import hashlib
from importlib.metadata import version
import io
import json
from pathlib import Path
import time

from e6_pass10_probe import PyBoy, read_live_payload

ROM = Path("build/gbc/eve_p10.gbc")
SHA = "78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133"
SYM = "3b7bf53fe066962ba9cbbed786b32851abe81bc31717414ed539acfa83b12d1c"
N = 1200
FRAME_NS = 70224 * 1_000_000_000 // 4194304
MARKS = (480, 720, N)


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verify():
    check(digest(ROM.read_bytes()) == SHA, "PASS 10 ROM mismatch")
    check(digest(ROM.with_suffix(".sym").read_bytes()) == SYM, "symbols mismatch")
    check(version("pyboy") == "2.9.0", "PyBoy version")


def write(path, obj):
    path.write_text(json.dumps(obj, indent=2, sort_keys=True) + "\n", encoding="utf8")


def seed(s, twin=False):
    a, b = (0x85EBCA6B, 0x55667788) if twin else (0x9E3779B9, 0x11223344)
    return (((s * a & 0xFFFFFFFF) ^ b) or 1).to_bytes(4, "little")


def tick(row):
    return int.from_bytes(row[140:144], "little")


class Session:
    def __init__(self, rng=None, ram=None, interactive=False):
        self.live = interactive
        self.rows, self.reads, self.outputs = [], [], []
        self.initial = None
        self.frame = 0
        self.held = 0
        self.saved = False
        self.rng = rng
        self.gb = gb = PyBoy(
            str(ROM),
            symbols=str(ROM.with_suffix(".sym")),
            ram_file=io.BytesIO(ram if ram is not None else b"\xff" * 8192),
            window="SDL2" if interactive else "null",
            no_input=True,
            cgb=True,
            sound_emulated=True,
            sound_volume=80 if interactive else 0,
            log_level="ERROR",
        )
        # Pace the SDL path ourselves, independently of PyBoy's audio queue.
        gb.set_emulation_speed(0)
        self.epoch = None
        self.addr = {
            n: gb.symbol_lookup("_p10_" + n)[1]
            for n in ("frames", "ready", "rng_endo", "save_count", "organism", "pred", "pool")
        }
        self.after("_p10_load_state", self.loaded)
        self.after("_p10_audio_step", self.audio)
        self.after("_p10_save_state", self.on_save)
        gb.hook_register(0, gb.symbol_lookup("_e2_step")[1], self.read, None)

    def state(self):
        return read_live_payload(self.gb, lambda n: self.addr[n[5:]])

    def after(self, name, fn):
        returns = set()
        armed = False

        def leave(_):
            nonlocal armed
            if armed:
                armed = False
                fn(None)

        def enter(_):
            nonlocal armed
            armed = True
            sp = self.gb.register_file.SP
            ret = self.gb.memory[sp] | self.gb.memory[sp + 1] << 8
            if ret not in returns:
                returns.add(ret)
                self.gb.hook_register(0, ret, leave, None)

        self.gb.hook_register(0, self.gb.symbol_lookup(name)[1], enter, None)

    def loaded(self, _):
        original = self.state()
        if self.rng is not None:
            check(tick(original) == 0 and original[144:] == seed(801), "not cold")
            for i, b in enumerate(self.rng):
                self.gb.memory[self.addr["rng_endo"] + i] = b
            check(self.state() == original[:144] + self.rng, "seed write")
        self.initial = self.state()

    def read(self, _):
        self.reads.append(self.gb.memory[self.addr["frames"]])

    def audio(self, _):
        self.rows.append(self.state())
        self.outputs.append(self.gb.memory[self.addr["frames"]])

    def on_save(self, _):
        self.snapshot = self.state()

    def advance(self, a=0):
        if self.live and self.epoch is None:
            self.epoch = time.perf_counter_ns()
        if self.held != a:
            (self.gb.button_press if a else self.gb.button_release)("a")
            self.held = a
        self.frame += 1
        check(self.frame < 7600, "frame timeout")
        check(self.gb.tick(1, self.live, True), "emulator stopped")
        if self.live:
            remaining = self.epoch + self.frame * FRAME_NS - time.perf_counter_ns()
            if remaining > 0:
                time.sleep(remaining / 1_000_000_000)

    def resume_check(self, folder):
        if self.held:
            self.gb.button_release("a")
            self.held = 0
        self.gb.button_press("start")
        while not self.gb.memory[self.addr["save_count"]]:
            self.advance()
        self.gb.button_release("start")
        saved = self.snapshot
        check(saved == self.rows[-1] and tick(saved) == N, "START tick")
        while len(self.rows) < N + 16:
            self.advance()
        ram = io.BytesIO()
        self.gb.stop(save=True, ram_file=ram)
        self.saved = True
        data = ram.getvalue()
        check(len(data) == 8192, "SRAM length")
        (folder / "resume.sav").write_bytes(data)
        warm = Session(ram=data)
        try:
            while len(warm.rows) < 16:
                warm.advance()
            check(warm.initial == saved, "resume boot")
            for i, row in enumerate(warm.rows):
                check(row == self.rows[N + i] and row[133] == 0, f"resume +{i + 1}")
        finally:
            warm.gb.stop(save=False)
        return {
            "save_tick": tick(saved),
            "sram_sha256": digest(data),
            "after16_sha256": digest(warm.rows[-1]),
        }


class Keyboard:
    def __init__(self):
        import sdl2
        from sdl2.ext import get_events

        self.sdl, self.events = sdl2, get_events
        self.down = 0
        # SDL can lose and regain focus while creating the window, before boot.
        self.startup = True

    def poll(self, frame=None, rows=None):
        s = self.sdl
        focused = True
        for e in self.events():
            if self.startup and e.type == s.SDL_WINDOWEVENT:
                if e.window.event == s.SDL_WINDOWEVENT_FOCUS_LOST:
                    focused = False
                    self.down = 0
                    continue
                if e.window.event == s.SDL_WINDOWEVENT_FOCUS_GAINED:
                    focused = True
            if e.type == s.SDL_QUIT or (
                e.type == s.SDL_WINDOWEVENT
                and e.window.event in (s.SDL_WINDOWEVENT_FOCUS_LOST, s.SDL_WINDOWEVENT_CLOSE)
            ):
                raise InterruptedError("focus lost or window closed")
            if e.type in (s.SDL_KEYDOWN, s.SDL_KEYUP):
                if e.key.keysym.sym == s.SDLK_ESCAPE:
                    raise InterruptedError("external stop")
                if e.key.keysym.sym == s.SDLK_a:
                    self.down = int(e.type == s.SDL_KEYDOWN)
        self.startup = False
        if not focused:
            raise InterruptedError("no focus at startup")
        return self.down


def synthetic(kind, t, phase, rows):
    if kind in ("off", "on"):
        return int(kind == "on")
    if kind == "L":
        # Two VBlanks every 12 ticks, rotating onset phase (including wrap).
        frame = (t - 2) * 6 + phase
        return int(frame >= 0 and 0 <= frame % 72 - (frame // 72) % 6 < 2)
    if kind == "I" and (479 <= t <= 482 or 719 <= t <= 722):
        return 1
    return int(t >= 4 and rows[t - 4][32] >= 84)


def capture(session, folder, kind, tape, keyboard, phase=None):
    s = session
    frames = []
    start = time.perf_counter_ns()
    while s.initial is None:
        if keyboard:
            keyboard.poll()
        s.advance()
    # First VBlank samples tick 1. Subsequent groups of six feed ticks 2..1200.
    with (folder / "frames.csv").open("w") as log:
        log.write("frame,vblank_mod256,relative_ns,physical,transmitted\n")
        while len(frames) < 6 * N:
            k = len(frames)
            t = 1 if k == 0 else 2 + (k - 1) // 6
            if tape is not None:
                raw, a = tape[k]
            else:
                raw = (
                    keyboard.poll(k, s.rows)
                    if keyboard
                    else synthetic(kind, t, (k - 1) % 6, s.rows)
                )
                a = 0 if kind == "I" and 481 <= t <= 720 else raw
            ns = time.perf_counter_ns()
            s.advance(a)
            vb = s.gb.memory[s.addr["frames"]]
            if vb == 0 and not frames and not s.gb.memory[s.addr["ready"]]:
                continue
            log.write(f"{k},{vb},{ns - start},{raw},{a}\n")
            frames.append((raw, a))
            check(vb == len(frames) % 256, f"VBlank {k}: {vb}")
            if len(frames) % 6 == 0:
                n = len(frames) // 6
                if phase is not None:
                    phase.sample(s, n, vb)
                check(len(s.rows) == n and s.state() == s.rows[-1], f"phase check {n}")
    return frames


def distance(a, b):
    return sum(abs(x - y) for x, y in zip(a[3:64:4], b[3:64:4]))


def metrics(rows, initial):
    lag = [r[136] for r in rows]
    active = [v != 255 for v in lag]
    edges = list(zip([False] + active, active))
    run = longest = 0
    for bit in active:
        run = run + 1 if bit else 0
        longest = max(longest, run)
    loss = next((i + 1 for i, a in enumerate(active[480:720]) if not a), None)
    recovery = next((i + 1 for i, a in enumerate(active[720:]) if a), None)
    return dict(
        locked=sum(active),
        first=active.index(True) + 1 if any(active) else None,
        entries=edges.count((False, True)),
        drops=edges.count((True, False)),
        changes=sum(a != b and 255 not in (a, b) for a, b in zip(lag, lag[1:])),
        longest=longest,
        lag_counts=dict(Counter(lag)),
        omega_sum=sum(r[138] for r in rows),
        y_count=sum(r[133] for r in rows),
        active480=active[479],
        active720=active[719],
        loss=loss if active[479] else None,
        recovery=recovery if active[479] and not active[719] else None,
        phase_locked=[sum(active[a:b]) for a, b in zip((0, 480, 720), MARKS)],
        weight_distance=[distance(initial, rows[n - 1]) for n in MARKS],
    )


def inspect_trace(s, frames, kind, folder):
    rows = s.rows
    check(len(rows) == len(s.reads) == N, "tick count")
    intervals = [(b - a) % 256 for a, b in zip(s.outputs, s.outputs[1:])]
    check(len(frames) == N * 6, "frame count")
    for k, (raw, a) in enumerate(frames):
        cut = kind == "I" and 6 * 479 + 1 <= k <= 6 * 719
        check(raw in (0, 1) and a == (0 if cut else raw), f"filter frame {k}")
    with (folder / "ticks.csv").open("w") as log:
        log.write("tick,read_vb_mod256,audio_vb_mod256,y,em,lag,omega,weights_hex\n")
        for i, r in enumerate(rows):
            check(tick(r) == i + 1, f"tick {i + 1}")
            check(s.reads[i] == (6 * i + 1) % 256, f"read interval {i + 1}")
            expected = max(a for _, a in frames[max(0, 6 * i - 5) : 6 * i + 1])
            check(r[133] == expected, f"latch {i + 1}")
            if kind == "I" and 480 <= i < 720:
                check(not r[133], f"leak {i + 1}")
            log.write(
                f"{i + 1},{s.reads[i]},{s.outputs[i]},{r[133]},{int(r[32] >= 84)},"
                f"{r[136]},{r[138]},{r[3:64:4].hex()}\n"
            )
    bad = next((i + 2 for i, v in enumerate(intervals) if v != 6), None)
    return dict(
        metrics(rows, s.initial),
        frames=len(frames),
        initial_sha256=digest(s.initial),
        trace_sha256=digest(b"".join(rows)),
        tape_sha256=digest(bytes(a for _, a in frames)),
        raw_sha256=digest(bytes(a for a, _ in frames)),
        y_sha256=digest(bytes(r[133] for r in rows)),
        audio_intervals=dict(Counter(intervals)),
        first_bad_audio=bad,
        strict_pass=bad is None,
    )


def run(
    folder, kind, number, arm, tape=None, live=False, phase_factory=None, keyboard_factory=Keyboard
):
    if live and phase_factory is None:
        from pass11_live import LivePhase

        phase_factory = LivePhase
    folder.mkdir()
    phase = phase_factory() if phase_factory else None
    s = Session(seed(number, arm == "J"), interactive=live)
    try:
        frames = capture(s, folder, kind, tape, keyboard_factory() if live else None, phase)
        rows = list(s.rows)
        summary = inspect_trace(s, frames, kind, folder)
        if phase is not None:
            summary["phase"] = phase.report(summary["trace_sha256"])
        if live:
            summary["host"] = phase.host_report(folder)
        summary.update(s.resume_check(folder))
        write(folder / "result.json", summary)
        return frames, rows, s.initial, summary
    except BaseException as exc:
        write(folder / "incomplete.json", {"ticks": len(s.rows), "error": repr(exc)})
        raise
    finally:
        if not s.saved:
            s.gb.stop(save=False)
        if phase is not None:
            phase.archive(folder)
        (folder / "trace.bin").write_bytes(b"".join(s.rows[:N]))
        if s.initial:
            (folder / "initial.bin").write_bytes(s.initial)


def compare(ref, replay, arm):
    frames, rows, init, _ = ref
    tape, other, boot, summary = replay
    check(frames == tape and init[:144] == boot[:144], "pairing")
    check((arm == "S") == (init == boot), "initial RNG")
    check(len(rows) == len(other) == N, "pair length")
    for n, (a, b) in enumerate(zip(rows, other), 1):
        check(a[133] == b[133], f"{arm} y tick {n}")
        if arm == "S":
            check(a == b, f"S state tick {n}")
    return dict(summary, distance_direct=[distance(rows[n - 1], other[n - 1]) for n in MARKS])


def synthetic_case(out, kind, number=None, phase_factory=None):
    if number is None:
        number = 21001 + ("L", "R", "I", "off", "on").index(kind)
    root = out / kind
    root.mkdir()
    write(root / "session.json", dict(seed=number, condition=kind, rom=SHA, synthetic=True))
    direct = run(root / "direct", kind, number, "direct", phase_factory=phase_factory)
    frames, rows, _, stats = direct
    result = {"seed": number, "direct": stats}
    if kind == "L":
        starts = [k for k, (_, a) in enumerate(frames) if a and not frames[k - 1][1]]
        check(len(starts) == 100 and stats["y_count"] == 116, "pulse count")
        for k in starts:
            check(frames[k + 1][1] and not frames[k + 2][1], f"pulse width {k}")
        result["direct"]["pulse_phases"] = dict(Counter((k - 1) % 6 for k in starts))
    if kind == "I":
        check([rows[i - 1][133] for i in (480, 481, 720, 721)] == [1, 0, 0, 1], "I edges")
    if kind in ("off", "on"):
        check(stats["y_count"] == (N if kind == "on" else 0), kind)
    else:
        for arm in ("S", "J"):
            replay = run(root / arm, kind, number, arm, frames, phase_factory=phase_factory)
            result[arm] = compare(direct, replay, arm)
    write(root / "summary.json", result)
    print(kind, stats["locked"], stats["audio_intervals"], flush=True)
    return result


def load_record(folder):
    check(not (folder / "direct/incomplete.json").exists(), "incomplete record")
    meta = json.loads((folder / "session.json").read_text())
    check(meta["rom"] == SHA, "record ROM")
    d = folder / "direct"
    stats = json.loads((d / "result.json").read_text())
    with (d / "frames.csv").open() as f:
        frames = [(int(r["physical"]), int(r["transmitted"])) for r in csv.DictReader(f)]
    data = (d / "trace.bin").read_bytes()
    initial = (d / "initial.bin").read_bytes()
    check(len(data) == 148 * N and len(frames) == 6 * N, "truncated record")
    check(
        digest(data) == stats["trace_sha256"] and digest(initial) == stats["initial_sha256"],
        "record state",
    )
    check(
        digest(bytes(a for _, a in frames)) == stats["tape_sha256"]
        and digest(bytes(a for a, _ in frames)) == stats["raw_sha256"],
        "record inputs",
    )
    check(initial[144:] == seed(meta["seed"]), "record seed")
    if meta.get("fixed_phase"):
        check((d / "fixed.bin").read_bytes() == data, "fixed trace mismatch")
        check(stats["phase"]["fixed_sha256"] == digest(data), "fixed digest mismatch")
    return meta, (frames, [data[i : i + 148] for i in range(0, len(data), 148)], initial, stats)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--case", choices=["L", "R", "I", "off", "on"])
    modes.add_argument("--record", nargs=2, metavar=("VISIT", "CONDITION"))
    modes.add_argument("--replay", type=Path, metavar="RECORD")
    parser.add_argument("--arm", choices=["S", "J"])
    args = parser.parse_args()
    verify()
    if args.arm and not args.replay:
        parser.error("--arm requires --replay")
    args.out.mkdir(parents=True)
    if args.record or args.replay:
        from pass11_phase import Phase
    if args.record:
        i, kind = args.record
        check(i in list("12345678") and kind in ("L", "R", "I"), "visit 1..8, condition L/R/I")
        number = 11001 + 3 * (int(i) - 1) + "LRI".index(kind)
        write(
            args.out / "session.json", dict(seed=number, condition=kind, rom=SHA, fixed_phase=True)
        )
        direct = run(args.out / "direct", kind, number, "direct", live=True)
        results = {kind: {"direct": direct[3]}}
    elif args.replay:
        meta, direct = load_record(args.replay)
        kind, number = meta["condition"], meta["seed"]
        results = {kind: {"direct": direct[3]}}
        for arm in [args.arm] if args.arm else ["S", "J"]:
            replay = run(args.out / arm, kind, number, arm, direct[0], phase_factory=Phase)
            results[kind][arm] = compare(direct, replay, arm)
    else:
        cases = [args.case] if args.case else ["off", "on", "L", "R", "I"]
        results = {k: synthetic_case(args.out, k) for k in cases}
    verify()
    write(args.out / "summary.json", results)
    if args.record or args.replay:
        if not results[kind]["direct"].get("host", {}).get("passed", True):
            raise SystemExit("FAIL: host timing; see summary.json")
        return
    if not all(r["strict_pass"] for v in results.values() for k, r in v.items() if k != "seed"):
        raise SystemExit("FAIL: audio cadence; see summary.json")


if __name__ == "__main__":
    main()
