"""Verify the linked SM83 diagnostic with PyBoy 2.9.0. Run from repository root."""

import hashlib
import json
from pathlib import Path

from pyboy import PyBoy


def verify():
    rom = Path("build/gbc/eve.gbc")
    output = Path("build/gbc-parity")
    reference = (output / "native.bin").read_bytes()
    if len(reference) != 432:
        raise ValueError("Invalid native reference size")
    cart = rom.read_bytes()
    if (len(cart), cart[0x143], cart[0x147:0x14A]) != (32768, 0xC0, bytes(3)):
        raise ValueError("Unexpected cartridge configuration")
    gb = PyBoy(str(rom), window="null", cgb=True, sound_emulated=False)
    gb.set_emulation_speed(0)
    address = lambda name: gb.symbol_lookup(name)[1]
    ready = address("_diagnostic_ready")
    state = address("Fmain$organism$0_0$0")
    field = address("Fmain$field$0_0$0")
    snapshots = address("_diagnostic_snapshots")
    starts = {}
    ticks = []
    costs = {"eve_step": {}, "render": {}}
    interrupted = {"eve_step": 0, "render": 0}
    intervals = []
    previous_entry = None

    def enter(name):
        nonlocal previous_entry
        if not gb.memory[ready]:
            return
        cycles = gb._cycles()  # CPU T-cycles, API in the pinned PyBoy release.
        raw = bytes(gb.memory[state:state + 32])
        pulse = gb.memory[field]
        regime = "propagation"
        if raw == bytes(32) and not pulse:
            regime = "silence"
        if raw == bytes([255] * 32):
            regime = "locked"
        if name == "eve_step":
            ticks.append(pulse)
            if previous_entry is not None:
                intervals.append((gb.frame_count - previous_entry[0], cycles - previous_entry[1]))
            previous_entry = gb.frame_count, cycles
        starts[name] = regime, cycles

    def leave(name):
        if name not in starts:
            return
        regime, start = starts.pop(name)
        # The exit symbol is on RET, whose 16 T-cycles complete the function.
        elapsed = gb._cycles() - start + 16
        costs[name].setdefault(regime, []).append(elapsed)
        if name == "render":
            if gb.memory[0xFF4F] & 1:
                raise ValueError("Renderer left VRAM attribute bank selected")
            base = 0x9C00 if gb.memory[0xFF40] & 8 else 0x9800
            for row in range(2):
                begin = base + (8 + row) * 32 + 2
                tiles = list(gb.memory[begin:begin + 16])
                expected = [1 + (gb.memory[state + 2 * i + row] >> 5) for i in range(16)]
                if tiles != expected:
                    raise ValueError("Rendered tiles differ from organism state")

    def vblank(_):
        for name in starts:
            interrupted[name] += 1

    def advance(max_frames, condition):
        for _ in range(max_frames):
            gb.tick(1, render=False, sound=False)
            if condition():
                return
        raise TimeoutError("Diagnostic did not reach expected checkpoint")

    try:
        for name, first, last in (
            ("eve_step", "_eve_step", "XG$eve_step$0$0"),
            ("render", "Fmain$render$0$0", "XFmain$render$0$0"),
        ):
            if cart[address(last)] != 0xC9:
                raise ValueError(f"{last} is not a RET instruction")
            gb.hook_register(0, address(first), enter, name)
            gb.hook_register(0, address(last), leave, name)
        gb.hook_register(0, 0x40, vblank, None)
        advance(300, lambda: gb.memory[ready] == 1)
        if gb.memory[0xFF4D] & 0x80 or gb.memory[0xFFFF] != 1:
            raise ValueError("Expected normal speed and only the VBlank interrupt")
        dump = bytes(gb.memory[snapshots:snapshots + len(reference)])
        (output / "emulator.bin").write_bytes(dump)
        if dump != reference:
            raise ValueError("Canonical emulator states differ from native states")
        advance(620, lambda: len(ticks) == 101)
        gb.button_press("a")
        advance(30, lambda: len(ticks) == 105)
        gb.button_release("a")
        advance(620, lambda: len(ticks) == 202)
        gb.button_press("a")
        advance(12, lambda: len(ticks) == 203)
        gb.button_release("a")
        advance(12, lambda: sum(map(len, costs["render"].values())) == 204)
        if [(i + 1, p) for i, p in enumerate(ticks) if p] != [(102, 128), (203, 128)]:
            raise ValueError("Button edges did not produce the expected input pulses")
        if bytes(gb.memory[state:state + 32]) != bytes([255] * 32):
            raise ValueError("Expected the locked state at the final tick")
        if len(intervals) != 203 or sum(map(len, costs["render"].values())) != 204:
            raise ValueError("Missing interactive tick or tile map check")
        ranges = {
            name: {regime: [len(v), min(v), max(v)] for regime, v in groups.items()}
            for name, groups in costs.items()
        }
        frame_gaps, cycle_gaps = zip(*intervals)
        return {
            "rom_sha256": hashlib.sha256(cart).hexdigest(),
            "state_sha256": hashlib.sha256(dump).hexdigest(),
            "ticks": len(ticks),
            "intervals": len(intervals),
            "frames_min_max": [min(frame_gaps), max(frame_gaps)],
            "elapsed_t_cycles": sum(cycle_gaps),
            "interval_t_cycles_min_max": [min(cycle_gaps), max(cycle_gaps)],
            "ticks_per_second": len(intervals) * 4194304 / sum(cycle_gaps),
            "cost_t_cycles_count_min_max": ranges,
            "vblank_during_call": interrupted,
        }
    finally:
        gb.stop(save=False)


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
