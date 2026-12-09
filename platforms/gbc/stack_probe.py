"""Measure written stack depth per phase on the diagnostic ROM with PyBoy."""

import argparse
from hashlib import sha256
from pathlib import Path

from pyboy import PyBoy


def run(rom, pattern):
    gb = PyBoy(str(rom), symbols=str(rom.with_suffix(".sym")), window="null",
               cgb=True, sound_emulated=False, log_level="ERROR")
    try:
        gb.set_emulation_speed(0)
        addr = lambda name: gb.symbol_lookup(name)[1]
        top = addr(".STACK")
        bank_start = addr("__RAMBANK")
        static_end = addr("s__HEAP_END")
        ready = addr("_diagnostic_ready")
        snapshots = addr("_diagnostic_snapshots")
        organism = addr("Fmain$organism$0_0$0")
        image = rom.read_bytes()
        start = addr(".code_start")
        load_sp = b"\x31" + top.to_bytes(2, "little")
        # Find the CRT's LD SP,imm16 close to its entry. Hook immediately after.
        if image[start:start + 32].count(load_sp) != 1:
            raise RuntimeError("Cannot identify the CRT stack initialization")
        armed = image.index(load_sp, start, start + 32) + len(load_sp)
        if not (static_end < bank_start == 0xD000 and top == 0xE000):
            raise RuntimeError("Unexpected stack/data layout in this build")

        measured = {}
        phase = None
        upper = top
        init_phases = iter(("fixture-silence", "fixture-pulse", "fixture-spatial", "display"))

        def finish():
            if phase is None:
                return
            mark = next((bank_start + i for i, value in
                         enumerate(gb.memory[bank_start:upper]) if value != pattern), upper)
            if mark == bank_start:
                raise RuntimeError("Watermark reached the bottom of the probe")
            measured[phase] = top - min(mark, gb.register_file.SP)

        def enter(name):
            nonlocal phase, upper
            if (gb.memory[0xFF70] & 7) not in (0, 1):
                raise RuntimeError("Unexpected WRAM bank at phase boundary")
            sp = gb.register_file.SP
            if not bank_start < sp <= top:
                raise RuntimeError("Stack pointer outside the tested window")
            finish()
            phase, upper = name, sp
            # Paint only unused bytes below SP. Live frames stay intact.
            if upper > bank_start:
                gb.memory[bank_start:upper] = bytes([pattern]) * (upper - bank_start)

        def after_stack_init(_):
            if gb.register_file.SP != top:
                raise RuntimeError("Unexpected initial SP")
            enter("startup")

        def init_state(_):
            enter(next(init_phases))

        def at_vsync(_):
            if phase == "display" and gb.memory[ready] == 1:
                enter("interactive")

        gb.hook_register(0, armed, after_stack_init, None)
        gb.hook_register(0, addr("_eve_init"), init_state, None)
        gb.hook_register(0, addr("_vsync"), at_vsync, None)
        for _ in range(300):
            gb.tick(1, False, False)
            if phase == "interactive":
                break
        else:
            raise RuntimeError("Interactive phase did not start")
        gb.tick(24, False, False)
        gb.button_press("a")
        gb.tick(30, False, False)
        gb.button_release("a")
        gb.tick(210, False, False)
        finish()
        if bytes(gb.memory[organism:organism + 32]) != bytes([255]) * 32:
            raise RuntimeError("Interactive pulse did not reach the locked state")
        digest = sha256(bytes(gb.memory[snapshots:snapshots + 432])).hexdigest()
        return measured, digest, top, bank_start, static_end
    finally:
        gb.stop(save=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    args = parser.parse_args()
    first = run(args.rom, 0x55)
    if run(args.rom, 0xAA) != first:
        raise RuntimeError("The two stack watermarks or fixtures disagree")
    levels, digest, top, bank_start, static_end = first
    print("ROM SHA-256", sha256(args.rom.read_bytes()).hexdigest())
    print("Fixture SHA-256", digest)
    print("initial_sp,bank_start,static_end")
    print(f"{top:04X},{bank_start:04X},{static_end:04X}")
    print("phase,observed_depth_bytes,lowest_observed_address")
    for phase, depth in levels.items():
        print(f"{phase},{depth},{top-depth:04X}")


if __name__ == "__main__":
    main()
