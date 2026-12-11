"""Measure the standalone C99 decision in PyBoy 2.9.0."""
import hashlib
import json
import sys
from pathlib import Path

from pyboy import PyBoy


def measure(rom, expected, pattern):
    gb = PyBoy(str(rom), window="null", cgb=True, sound_emulated=False)
    gb.set_emulation_speed(0)
    try:
        def addr(symbol):
            return gb.symbol_lookup(symbol)[1]

        start = addr("_e5_decision")
        probe = addr("_e5_probe")
        ready = addr("_e5_ready")
        top = addr(".STACK")
        bank = 0xD000
        assert addr("s__HEAP_END") < bank < top == 0xE000
        measured = {}

        def enter(_):
            sp = gb.register_file.SP
            assert bank < sp <= top and gb.memory[0xFF70] & 7 in (0, 1)
            assert gb.memory[0xFF4D] & 0x80 == 0
            return_pc = gb.memory[sp] | gb.memory[sp + 1] << 8
            gb.hook_register(0, return_pc, leave, None)
            gb.memory[bank:sp] = bytes([pattern]) * (sp - bank)
            measured["sp"] = sp
            measured["start"] = gb._cycles()

        def leave(_):
            measured["tCycles"] = gb._cycles() - measured["start"]
            used = gb.memory[bank:measured["sp"]]
            floor = next((bank + i for i, b in enumerate(used) if b != pattern), measured["sp"])
            assert floor > bank
            measured["stackBytesFromRuntimeTop"] = top - floor

        gb.hook_register(0, start, enter, None)
        for _ in range(3000):
            gb.tick(1, False, False)
            if gb.memory[ready]:
                break
        else:
            raise RuntimeError("Decision did not finish")
        snapshot = bytes(gb.memory[probe:probe + len(expected)])
        assert snapshot == expected
        return {key: measured[key] for key in ("tCycles", "stackBytesFromRuntimeTop")}
    finally:
        gb.stop(save=False)


if __name__ == "__main__":
    rom, native = map(Path, sys.argv[1:])
    trace = native.read_bytes()
    endpoint = trace[4095 * 70:4096 * 70 + 2]
    assert len(endpoint) == 72
    result = measure(rom, endpoint, 0x55)
    assert result == measure(rom, endpoint, 0xAA)
    result["romSha256"] = hashlib.sha256(rom.read_bytes()).hexdigest()
    result["snapshotSha256"] = hashlib.sha256(endpoint).hexdigest()
    print(json.dumps(result, indent=2))
