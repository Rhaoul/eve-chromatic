"""Verify E2 (Mycelium) SM83 parity, interactive tile ROM, T-cycles, and stack with PyBoy."""

import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path("build/gbc-emulator").resolve()))
from pyboy import PyBoy


SNAP_BYTES = 84
SNAP_COUNT = 12
TOTAL_BYTES = SNAP_BYTES * SNAP_COUNT


def py_reference():
    """Independent Python calculation of the 1008-byte E2 canonical parity suite."""
    def clip8(v):
        return 0 if v < 0 else (255 if v > 255 else v)

    def step_once(x, r, e, w, pool, u, regen, tick):
        nx, nr, ne, nw, up = [0] * 16, [0] * 16, [0] * 16, [0] * 16, [0] * 16
        for i in range(16):
            xl, xr = x[(i - 1) % 16], x[(i + 1) % 16]
            demand = 0 if x[i] == 0 else min(12, x[i] // 16 + 4)
            u_i = min(demand, pool[i], 255 - e[i])
            e_mid = e[i] + u_i
            cb = min(e_mid, 2)
            e_avail = e_mid - cb
            if e_avail == 0:
                xn, ca = 0, 0
            else:
                wl = w[i]
                wr = 64 - wl
                diffuse = (wl * xl + wr * xr + 64 * x[i]) // 128
                drive = diffuse - (x[i] // 4) + u[i] - 4 - (r[i] // 4) + (e_avail // 8 + 4)
                raw = clip8(drive)
                xn = 16 * e_avail + 15 if raw // 16 > e_avail else raw
                ca = xn // 16
            wn = w[i]
            if e_avail >= 32 and xn > x[i]:
                if xl >= xr + 8 and wn < 56:
                    wn += 1
                elif xr >= xl + 8 and wn > 8:
                    wn -= 1
            nx[i], ne[i], nr[i], nw[i], up[i] = xn, e_avail - ca, clip8(r[i] - 8 + xn // 8), wn, u_i
        npool = [0] * 16
        for i in range(16):
            after = pool[i] - up[i]
            npool[i] = after + min(regen, 64 - after)
        return nx, nr, ne, nw, npool, (tick + 1) & 0xFFFFFFFF

    def enc(x, r, e, w, pool, tick):
        b = bytearray()
        for i in range(16):
            b.extend((x[i], r[i], e[i], w[i]))
        b.extend(pool)
        b.extend(tick.to_bytes(4, "little"))
        return bytes(b)

    out = bytearray()
    # 1. steady
    x, r, e, w, pool, tick = [64] * 16, [0] * 16, [128] * 16, [32] * 16, [32] * 16, 0
    for s in range(1, 65):
        x, r, e, w, pool, tick = step_once(x, r, e, w, pool, [0] * 16, 6, tick)
        if s in (1, 8, 32, 64):
            out.extend(enc(x, r, e, w, pool, tick))
    # 2. wave-cw-plastic
    x, r, e, w, pool, tick = [64] * 16, [0] * 16, [128] * 16, [32] * 16, [32] * 16, 0
    for s in range(1, 129):
        u = [0] * 16
        if (s & 1) == 1:
            u[((s - 1) // 2) & 15] = 128
        x, r, e, w, pool, tick = step_once(x, r, e, w, pool, u, 6, tick)
        if s in (16, 32, 64, 128):
            out.extend(enc(x, r, e, w, pool, tick))
    # 3. source0-famine-wrap
    x, r, e, w, pool, tick = [64] * 16, [0] * 16, [128] * 16, [32] * 16, [32] * 16, 4294967294
    for s in range(1, 65):
        u = [0] * 16
        if ((s - 1) & 15) == 0:
            u[0] = 128
        regen = 0 if 17 <= s <= 32 else 6
        x, r, e, w, pool, tick = step_once(x, r, e, w, pool, u, regen, tick)
        if s in (1, 2, 32, 64):
            out.extend(enc(x, r, e, w, pool, tick))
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
        ready = addr("_e2_ready")
        snapshots = addr("_e2_snapshots")
        organism = addr("_e2_organism")

        code_start = addr(".code_start")
        load_sp = b"\x31" + top.to_bytes(2, "little")
        if cart[code_start:code_start + 32].count(load_sp) != 1:
            raise RuntimeError("Cannot find CRT LD SP,imm16")
        armed = cart.index(load_sp, code_start, code_start + 32) + len(load_sp)

        starts = {}
        return_hooks = set()
        costs = {"e2_step": [], "e2_env_apply": [], "e2_render": []}
        interrupted = {"e2_step": 0, "e2_env_apply": 0, "e2_render": 0}
        intervals = []
        prev_entry = None
        painted = False
        tile_checks = 0
        observations = {}

        def on_sp_init(_):
            nonlocal painted
            if gb.register_file.SP != top:
                raise RuntimeError("Unexpected initial SP")
            gb.memory[bank_start:top] = bytes([pattern]) * (top - bank_start)
            painted = True

        def leave(name):
            nonlocal tile_checks
            if name not in starts:
                return
            start = starts.pop(name)
            costs[name].append(gb._cycles() - start)
            if name == "e2_render":
                if gb.memory[0xFF4F] & 1:
                    raise ValueError("Renderer left VRAM attribute bank selected")
                base = 0x9C00 if gb.memory[0xFF40] & 8 else 0x9800
                org = bytes(gb.memory[organism:organism + 64])
                rows = (
                    (5, [1 + (org[4 * i] >> 5) for i in range(16)]),
                    (7, [1 + (org[4 * i + 1] >> 5) for i in range(16)]),
                    (9, [1 + (org[4 * i + 2] >> 5) for i in range(16)]),
                    (11, [9 + ((org[4 * i + 3] - 8) // 6) for i in range(16)]),
                )
                for y, expected in rows:
                    begin = base + y * 32 + 2
                    actual = list(gb.memory[begin:begin + 16])
                    if actual != expected:
                        raise ValueError(f"VRAM tile mismatch on row {y}: {actual} != {expected}")
                tile_checks += 1

        def enter(name):
            nonlocal prev_entry
            if not gb.memory[ready] or len(costs["e2_render"]) >= 64:
                return
            cy = gb._cycles()
            if name == "e2_step":
                if prev_entry is not None:
                    intervals.append((gb.frame_count - prev_entry[0], cy - prev_entry[1]))
                prev_entry = (gb.frame_count, cy)
            sp = gb.register_file.SP
            ret_addr = gb.memory[sp] | (gb.memory[sp + 1] << 8)
            if (name, ret_addr) not in return_hooks:
                gb.hook_register(0, ret_addr, leave, name)
                return_hooks.add((name, ret_addr))
            starts[name] = cy

        def on_vbl(_):
            for name in starts:
                interrupted[name] += 1

        def advance(max_frames, cond):
            for _ in range(max_frames):
                gb.tick(1, False, False)
                if cond():
                    return
            raise TimeoutError("ROM did not reach expected checkpoint")

        def read_metrics():
            org = bytes(gb.memory[organism:organism + 64])
            sum_e = sum(org[4 * i + 2] for i in range(16))
            bias_w = sum(org[4 * i + 3] - 32 for i in range(16))
            return sum_e, bias_w

        gb.hook_register(0, armed, on_sp_init, None)
        for name in ("e2_step", "e2_env_apply", "e2_render"):
            gb.hook_register(0, addr("_" + name), enter, name)
        gb.hook_register(0, 0x40, on_vbl, None)

        # Wait for boot parity suite to finish
        advance(400, lambda: gb.memory[ready] == 1)
        if not painted:
            raise RuntimeError("Stack sentinel was not painted")
        if gb.memory[0xFF4D] & 0x80:
            raise ValueError("Expected CGB normal speed")

        dump = bytes(gb.memory[snapshots:snapshots + TOTAL_BYTES])
        if dump != native_bin:
            raise ValueError("Emulator E2 parity dump differs from native C99")

        # Interactive scenario (64 ticks total)
        # 1..16: silence
        advance(120, lambda: len(costs["e2_render"]) == 16)
        observations["after_silence_sum_e"], observations["after_silence_bias_w"] = read_metrics()

        # 17..32: RIGHT held (clockwise wave -> polarize w_L > 32)
        gb.button_press("right")
        advance(120, lambda: len(costs["e2_render"]) == 32)
        gb.button_release("right")
        observations["after_right_sum_e"], observations["after_right_bias_w"] = read_metrics()
        if observations["after_right_bias_w"] <= 0:
            raise ValueError("Expected positive clockwise polarization after RIGHT")

        # 33..48: DOWN held (interactive famine -> energy drops)
        gb.button_press("down")
        advance(120, lambda: len(costs["e2_render"]) == 48)
        gb.button_release("down")
        observations["after_famine_sum_e"], observations["after_famine_bias_w"] = read_metrics()
        if observations["after_famine_sum_e"] >= observations["after_right_sum_e"]:
            raise ValueError("Expected energy drop during DOWN interactive famine")

        # 49..64: recovery + A edge impulse
        gb.button_press("a")
        advance(12, lambda: len(costs["e2_render"]) == 49)
        gb.button_release("a")
        advance(120, lambda: len(costs["e2_render"]) == 64)
        observations["after_recovery_sum_e"], observations["after_recovery_bias_w"] = read_metrics()
        if observations["after_recovery_sum_e"] <= observations["after_famine_sum_e"]:
            raise ValueError("Expected energy recovery after releasing DOWN")

        mark = next((bank_start + i for i, v in enumerate(gb.memory[bank_start:top])
                     if v != pattern), top)
        if mark == bank_start:
            raise RuntimeError("Stack watermark reached bottom of RAM bank")
        stack_depth = top - min(mark, gb.register_file.SP)

        frame_gaps, cycle_gaps = zip(*intervals)
        return {
            "rom_sha256": hashlib.sha256(cart).hexdigest(),
            "snapshots_sha256": hashlib.sha256(dump).hexdigest(),
            "snapshots_bytes": len(dump),
            "initial_sp": f"{top:04X}",
            "bank_start": f"{bank_start:04X}",
            "static_end": f"{static_end:04X}",
            "stack_written_bytes": stack_depth,
            "interactive_ticks": len(costs["e2_render"]),
            "vram_tile_checks": tile_checks,
            "intervals": len(intervals),
            "frames_min_max": [min(frame_gaps), max(frame_gaps)],
            "interval_t_cycles_min_max": [min(cycle_gaps), max(cycle_gaps)],
            "ticks_per_second": round(len(intervals) * 4194304 / sum(cycle_gaps), 5),
            "e2_step_t_cycles": {
                "min": min(costs["e2_step"]),
                "max": max(costs["e2_step"]),
                "mean": round(sum(costs["e2_step"]) / len(costs["e2_step"]), 1),
            },
            "e2_env_apply_t_cycles": {
                "min": min(costs["e2_env_apply"]),
                "max": max(costs["e2_env_apply"]),
                "mean": round(sum(costs["e2_env_apply"]) / len(costs["e2_env_apply"]), 1),
            },
            "e2_render_t_cycles": {
                "min": min(costs["e2_render"]),
                "max": max(costs["e2_render"]),
                "mean": round(sum(costs["e2_render"]) / len(costs["e2_render"]), 1),
            },
            "vblank_during_call": interrupted,
            "interactive_observations": observations,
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
        raise ValueError("Native C99 E2 parity dump disagrees with independent Python reference")

    res_55 = run_probe(args.rom, native, 0x55)
    res_aa = run_probe(args.rom, native, 0xAA)
    if res_55 != res_aa:
        raise RuntimeError("Dual stack sentinel runs (0x55 vs 0xAA) disagreed")

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(res_55, indent=2) + "\n", encoding="ascii")
    print(json.dumps(res_55, indent=2))


if __name__ == "__main__":
    main()
