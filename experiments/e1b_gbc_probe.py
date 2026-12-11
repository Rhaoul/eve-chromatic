"""Verify E1b (regulated-inhibit) SM83 parity, T-cycles, cadence, and stack with PyBoy."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path("build/gbc-emulator").resolve()))
from pyboy import PyBoy


SNAP_BYTES = 68
SNAP_COUNT = 12
TOTAL_BYTES = SNAP_BYTES * SNAP_COUNT


def py_reference():
    """Independent Python calculation of the 816-byte canonical parity suite."""
    def clip8(v):
        return 0 if v < 0 else (255 if v > 255 else v)

    def step_once(x, r, e, pool, u, regen, tick):
        nx, nr, ne, up = [0] * 16, [0] * 16, [0] * 16, [0] * 16
        for i in range(16):
            demand = 0 if x[i] == 0 else min(12, x[i] // 16 + 4)
            u_i = min(demand, pool[i], 255 - e[i])
            e_mid = e[i] + u_i
            cb = min(e_mid, 2)
            e_avail = e_mid - cb
            if e_avail == 0:
                xn, ca = 0, 0
            else:
                diffuse = (x[(i - 1) % 16] + x[(i + 1) % 16] + 2 * x[i]) // 4
                drive = diffuse - (x[i] // 4) + u[i] - 4 - (r[i] // 4) + (e_avail // 8 + 4)
                raw = clip8(drive)
                xn = 16 * e_avail + 15 if raw // 16 > e_avail else raw
                ca = xn // 16
            nx[i] = xn
            ne[i] = e_avail - ca
            nr[i] = clip8(r[i] - 8 + xn // 8)
            up[i] = u_i
        npool = [0] * 16
        for i in range(16):
            after = pool[i] - up[i]
            npool[i] = after + min(regen, 64 - after)
        return nx, nr, ne, npool, (tick + 1) & 0xFFFFFFFF

    def enc(x, r, e, pool, tick):
        b = bytearray()
        for i in range(16):
            b.extend((x[i], r[i], e[i]))
        b.extend(pool)
        b.extend(tick.to_bytes(4, "little"))
        return bytes(b)

    out = bytearray()
    # 1. steady-tight
    x, r, e, pool, tick = [64] * 16, [0] * 16, [128] * 16, [32] * 16, 0
    for s in range(1, 65):
        x, r, e, pool, tick = step_once(x, r, e, pool, [0] * 16, 6, tick)
        if s in (1, 8, 32, 64):
            out.extend(enc(x, r, e, pool, tick))
    # 2. famine-recovery
    x, r, e, pool, tick = [64] * 16, [0] * 16, [128] * 16, [32] * 16, 0
    for s in range(1, 65):
        x, r, e, pool, tick = step_once(x, r, e, pool, [0] * 16, 0 if s <= 32 else 6, tick)
        if s in (16, 32, 48, 64):
            out.extend(enc(x, r, e, pool, tick))
    # 3. shock-wrap
    x, r, e, pool, tick = [64] * 16, [0] * 16, [128] * 16, [32] * 16, 4294967294
    for s in range(1, 33):
        u = [0] * 16
        if s == 1:
            u[0] = 128
        elif s == 2:
            u[8] = 128
        elif s == 16:
            u = [128] * 16
        elif s == 32:
            u[4] = 255
        x, r, e, pool, tick = step_once(x, r, e, pool, u, 6, tick)
        if s in (1, 2, 16, 32):
            out.extend(enc(x, r, e, pool, tick))
    return bytes(out)


def run_probe(rom_path, native_bin, pattern):
    cart = rom_path.read_bytes()
    if (len(cart), cart[0x143], cart[0x147:0x14A]) != (32768, 0xC0, bytes(3)):
        raise ValueError("Unexpected CGB cartridge header")
    gb = PyBoy(str(rom_path), symbols=str(rom_path.with_suffix(".sym")),
               window="null", cgb=True, sound_emulated=False, log_level="ERROR")
    try:
        gb.set_emulation_speed(0)
        addr = lambda name: gb.symbol_lookup(name)[1]
        top = addr(".STACK")
        bank_start = 0xD000
        static_end = addr("s__HEAP_END")
        if not (static_end < bank_start and top == 0xE000):
            raise RuntimeError("Unexpected stack/data layout")
        ready = addr("_e1b_ready")
        paced_done = addr("_e1b_paced_done")
        snapshots = addr("_e1b_snapshots")

        code_start = addr(".code_start")
        load_sp = b"\x31" + top.to_bytes(2, "little")
        if cart[code_start:code_start + 32].count(load_sp) != 1:
            raise RuntimeError("Cannot find CRT LD SP,imm16")
        armed = cart.index(load_sp, code_start, code_start + 32) + len(load_sp)

        starts = {}
        return_hooks = set()
        costs = {"e1b_step": [], "e1b_env_apply": []}
        interrupted = {"e1b_step": 0, "e1b_env_apply": 0}
        intervals = []
        prev_entry = None
        painted = False

        def on_sp_init(_):
            nonlocal painted
            if gb.register_file.SP != top:
                raise RuntimeError("Unexpected initial SP")
            gb.memory[bank_start:top] = bytes([pattern]) * (top - bank_start)
            painted = True

        def leave(name):
            if name not in starts:
                return
            start, ret_addr = starts.pop(name)
            costs[name].append(gb._cycles() - start)

        def enter(name):
            nonlocal prev_entry
            if not gb.memory[ready] or gb.memory[paced_done]:
                return
            cy = gb._cycles()
            if name == "e1b_step":
                if prev_entry is not None:
                    intervals.append((gb.frame_count - prev_entry[0], cy - prev_entry[1]))
                prev_entry = (gb.frame_count, cy)
            sp = gb.register_file.SP
            ret_addr = gb.memory[sp] | (gb.memory[sp + 1] << 8)
            if (name, ret_addr) not in return_hooks:
                gb.hook_register(0, ret_addr, leave, name)
                return_hooks.add((name, ret_addr))
            starts[name] = (cy, ret_addr)

        def on_vbl(_):
            for name in starts:
                interrupted[name] += 1

        gb.hook_register(0, armed, on_sp_init, None)
        gb.hook_register(0, addr("_e1b_step"), enter, "e1b_step")
        gb.hook_register(0, addr("_e1b_env_apply"), enter, "e1b_env_apply")
        gb.hook_register(0, 0x40, on_vbl, None)

        for _ in range(1000):
            gb.tick(1, False, False)
            if gb.memory[paced_done] == 1:
                break
        else:
            raise TimeoutError("Paced E1b bench did not complete")

        if not painted:
            raise RuntimeError("Stack sentinel was not painted")
        if gb.memory[0xFF4D] & 0x80:
            raise ValueError("Expected CGB normal speed")

        dump = bytes(gb.memory[snapshots:snapshots + TOTAL_BYTES])
        if dump != native_bin:
            raise ValueError("Emulator parity dump differs from native C99")

        mark = next((bank_start + i for i, v in enumerate(gb.memory[bank_start:top])
                     if v != pattern), top)
        if mark == bank_start:
            raise RuntimeError("Stack watermark reached bottom of RAM bank")
        stack_depth = top - min(mark, gb.register_file.SP)

        if len(costs["e1b_step"]) != 64 or len(costs["e1b_env_apply"]) != 64:
            raise ValueError(f"Expected 64 paced calls, got {len(costs['e1b_step'])}")
        frame_gaps, cycle_gaps = zip(*intervals)
        return {
            "rom_sha256": hashlib.sha256(cart).hexdigest(),
            "snapshots_sha256": hashlib.sha256(dump).hexdigest(),
            "snapshots_bytes": len(dump),
            "initial_sp": f"{top:04X}",
            "bank_start": f"{bank_start:04X}",
            "static_end": f"{static_end:04X}",
            "stack_written_bytes": stack_depth,
            "paced_ticks": len(costs["e1b_step"]),
            "intervals": len(intervals),
            "frames_min_max": [min(frame_gaps), max(frame_gaps)],
            "interval_t_cycles_min_max": [min(cycle_gaps), max(cycle_gaps)],
            "ticks_per_second": round(len(intervals) * 4194304 / sum(cycle_gaps), 5),
            "e1b_step_t_cycles": {
                "min": min(costs["e1b_step"]),
                "max": max(costs["e1b_step"]),
                "mean": round(sum(costs["e1b_step"]) / len(costs["e1b_step"]), 1),
            },
            "e1b_env_apply_t_cycles": {
                "min": min(costs["e1b_env_apply"]),
                "max": max(costs["e1b_env_apply"]),
                "mean": round(sum(costs["e1b_env_apply"]) / len(costs["e1b_env_apply"]), 1),
            },
            "vblank_during_call": interrupted,
        }
    finally:
        gb.stop(save=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("native_bin", type=Path)
    parser.add_argument("out_json", type=Path)
    args = parser.parse_args()

    native = args.native_bin.read_bytes()
    py_ref = py_reference()
    if native != py_ref:
        raise ValueError("Native C99 parity dump disagrees with independent Python reference")

    res_55 = run_probe(args.rom, native, 0x55)
    res_aa = run_probe(args.rom, native, 0xAA)
    if res_55 != res_aa:
        raise RuntimeError("Dual stack sentinel runs (0x55 vs 0xAA) disagreed")

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(res_55, indent=2) + "\n", encoding="ascii")
    print(json.dumps(res_55, indent=2))


if __name__ == "__main__":
    main()
