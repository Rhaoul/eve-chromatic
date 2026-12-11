"""Verify and time the paced E5 slices in PyBoy 2.9.0."""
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

        def local(symbol):
            return addr(f"Fe5_fixed_bench${symbol}$0_0$0")

        data = [(local("base"), 2), (local("tables"), 32), (local("errors"), 36)]
        progress = local("progress")
        frames = addr("_e5_frames")
        probe = addr("_e5_probe")
        ready = addr("_e5_ready")
        main = addr("_main")
        main_end = addr("XG$main$0$0")
        # SDCC's LD HL, ready / LD (HL), 1 sequence in the profiled build.
        store_ready = b"\x21" + ready.to_bytes(2, "little") + b"\x36\x01"
        image = rom.read_bytes()
        assert image[main:main_end].count(store_ready) == 1
        published_pc = image.index(store_ready, main, main_end) + len(store_ready)
        top = addr(".STACK")
        bank = 0xD000
        assert addr("s__HEAP_END") < bank < top == 0xE000
        slices = []
        stack = {}
        publication = {}

        def enter(_):
            sp = gb.register_file.SP
            return_pc = gb.memory[sp] | gb.memory[sp + 1] << 8
            if not slices:
                assert bank < sp <= top and gb.memory[0xFF70] & 7 in (0, 1)
                assert gb.memory[0xFF4D] & 0x80 == 0
                gb.memory[bank:sp] = bytes([pattern]) * (sp - bank)
                stack.update(sp=sp, return_pc=return_pc)
                gb.hook_register(0, return_pc, leave, None)
            assert return_pc == stack["return_pc"]
            slices.append({"start": gb._cycles(), "vblank": gb.memory[frames]})

        def leave(_):
            slices[-1]["end"] = gb._cycles()
            i = len(slices)
            assert gb.memory[progress] | gb.memory[progress + 1] << 8 == 16 * i
            snapshot = b"".join(bytes(gb.memory[start:start + size]) for start, size in data)
            assert snapshot == expected[(i - 1) * 70:i * 70], f"slice {i}"

        def ready_to_idle(_):
            assert gb.memory[ready] == 1
            publication.setdefault("cycles", gb._cycles())

        gb.hook_register(0, addr("_e5_slice"), enter, None)
        gb.hook_register(0, published_pc, ready_to_idle, None)
        for _ in range(2500):
            gb.tick(1, False, False)
            if publication:
                break
        assert len(slices) == 256 and publication, (
            len(slices), publication, gb.memory[ready], gb.memory[frames],
            gb.register_file.PC, gb.memory[0xFF40], gb.memory[0xFFFF]
        )
        endpoint = bytes(gb.memory[probe:probe + 72])
        assert endpoint == expected[255 * 70:256 * 70 + 2]
        used = gb.memory[bank:stack["sp"]]
        floor = next((bank + i for i, b in enumerate(used) if b != pattern), stack["sp"])
        assert floor > bank
        elapsed = [row["end"] - row["start"] for row in slices]
        intervals = [b["start"] - a["start"] for a, b in zip(slices, slices[1:])]
        gaps = [(b["vblank"] - a["vblank"]) & 255 for a, b in zip(slices, slices[1:])]
        return {
            "sliceCycles": elapsed,
            "startIntervals": intervals,
            "vblankGaps": gaps,
            "totalSliceCycles": sum(elapsed),
            "minSliceCycles": min(elapsed),
            "maxSliceCycles": max(elapsed),
            "worstSlice": elapsed.index(max(elapsed)) + 1,
            "decisionLatency": slices[-1]["end"] - slices[0]["start"],
            "publicationLatency": publication["cycles"] - slices[0]["start"],
            "stackBytesFromRuntimeTop": top - floor,
            "endpointSha256": hashlib.sha256(endpoint).hexdigest(),
        }
    finally:
        gb.stop(save=False)


if __name__ == "__main__":
    rom, reference, output = map(Path, sys.argv[1:])
    expected = reference.read_bytes()
    assert len(expected) == 256 * 70 + 2 + 256 * 8
    result = measure(rom, expected, 0x55)
    assert result == measure(rom, expected, 0xAA)
    result["romSha256"] = hashlib.sha256(rom.read_bytes()).hexdigest()
    result["referenceSha256"] = hashlib.sha256(expected).hexdigest()
    output.write_bytes((json.dumps(result, separators=(",", ":")) + "\n").encode())
    print({k: v for k, v in result.items() if not isinstance(v, list)})
    print("VBlank gaps:", sorted(set(result["vblankGaps"])),
          "interval extremes:", min(result["startIntervals"]), max(result["startIntervals"]))
