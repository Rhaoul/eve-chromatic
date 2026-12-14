"""Verify PASS 09 Chromatic expression (tiles + 4-channel GBC APU), 3-way parity, and SM83 budgets."""

import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path("build/gbc-emulator").resolve()))
from pyboy import PyBoy


PARITY_BYTES = 144
M_ON = 1536
M_OFF = 768
K_LOCK = 16
LAG_NONE = 0xFF
ERR_INIT = 16384

RING_X = (9, 11, 13, 13, 13, 13, 13, 11, 9, 7, 5, 5, 5, 5, 5, 7)
RING_Y = (4, 4, 4, 6, 8, 10, 12, 12, 12, 12, 12, 10, 8, 6, 4, 4)
EDGE_X = (10, 12, 13, 13, 13, 13, 12, 10, 8, 6, 5, 5, 5, 5, 6, 8)
EDGE_Y = (4, 4, 5, 7, 9, 11, 12, 12, 12, 12, 11, 9, 7, 5, 4, 4)
HALO_X = (9, 9, 9, 9)
HALO_Y = (2, 5, 11, 14)


def xorshift32(rng):
    rng = (rng ^ ((rng << 13) & 0xFFFFFFFF)) & 0xFFFFFFFF
    rng = (rng ^ (rng >> 17)) & 0xFFFFFFFF
    rng = (rng ^ ((rng << 5) & 0xFFFFFFFF)) & 0xFFFFFFFF
    return rng


def py_boot_reference():
    def clip8(v):
        return 0 if v < 0 else (255 if v > 255 else v)

    def ewma128(acc, val):
        return ((acc << 7) - acc + val + 64) >> 7

    def step_e2(x, r, e, w, pool, u, tick):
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
        npool = [pool[i] - up[i] + min(6, 64 - (pool[i] - up[i])) for i in range(16)]
        return nx, nr, ne, nw, npool, (tick + 1) & 0xFFFFFFFF

    rng_endo = ((801 * 0x9E3779B9) & 0xFFFFFFFF) ^ 0x11223344
    rng_src = ((801 * 0xC2B2AE35) & 0xFFFFFFFF) ^ 0x99AABBCC
    x, r, e, w, pool, tick = [64] * 16, [0] * 16, [128] * 16, [32] * 16, [32] * 16, 0
    base = [128, 128]
    tables = [[128] * 4 for _ in range(8)]
    err_ewma = [ERR_INIT] * 9
    em_hist = prev_y = best_lag = cand_lag = lock_streak = omega = 0
    active_lag = LAG_NONE

    for _ in range(7):
        rng_endo = xorshift32(rng_endo)
        u = [0] * 16
        if (rng_endo >> 24) & 1:
            u[8] = 64
        x, r, e, w, pool, tick = step_e2(x, r, e, w, pool, u, tick)
        em = 1 if x[8] >= 84 else 0
        em_hist = ((em_hist << 1) | em) & 0xFF

    for _ in range(160):
        rng_endo = xorshift32(rng_endo)
        rng_src = xorshift32(rng_src)
        roll = (rng_src >> 24) & 255
        u = [0] * 16
        if (rng_endo >> 24) & 1:
            u[8] = 64 + (omega >> 2)
        if prev_y:
            u[0] = 128
        x, r, e, w, pool, tick = step_e2(x, r, e, w, pool, u, tick)
        em = 1 if x[8] >= 84 else 0
        next_hist = ((em_hist << 1) | em) & 0xFF
        if roll < 128:
            y_bit = (next_hist >> 3) & 1
        elif roll < 224:
            y_bit = prev_y
        else:
            y_bit = roll & 1
        em_hist = next_hist
        y255 = 255 if y_bit else 0
        err_ewma[0] = ewma128(err_ewma[0], (base[prev_y] - y255) ** 2)
        base[prev_y] = (7 * base[prev_y] + y255 + 4) >> 3
        best_err = 0xFFFF
        best_i = 0
        for i in range(8):
            k = (prev_y << 1) | ((em_hist >> i) & 1)
            ev = ewma128(err_ewma[i + 1], (tables[i][k] - y255) ** 2)
            err_ewma[i + 1] = ev
            tables[i][k] = (7 * tables[i][k] + y255 + 4) >> 3
            if ev < best_err:
                best_err = ev
                best_i = i
        best_lag = best_i
        gap = err_ewma[0] - best_err if err_ewma[0] > best_err else 0
        if active_lag == LAG_NONE:
            if gap >= M_ON:
                if lock_streak > 0 and cand_lag == best_i:
                    lock_streak += 1
                else:
                    cand_lag = best_i
                    lock_streak = 1
                if lock_streak >= K_LOCK:
                    active_lag = best_i
                    lock_streak = 0
            else:
                lock_streak = 0
        else:
            act_err = err_ewma[1 + active_lag]
            if err_ewma[0] <= act_err or (err_ewma[0] - act_err) <= M_OFF:
                active_lag = LAG_NONE
                lock_streak = 0
            elif best_i != active_lag and gap >= M_ON:
                if lock_streak > 0 and cand_lag == best_i:
                    lock_streak += 1
                else:
                    cand_lag = best_i
                    lock_streak = 1
                if lock_streak >= K_LOCK:
                    active_lag = best_i
                    lock_streak = 0
            else:
                lock_streak = 0

        if active_lag == LAG_NONE:
            omega = 0
        else:
            act_err = err_ewma[1 + active_lag]
            gap_act = err_ewma[0] - act_err if err_ewma[0] > act_err else 0
            above = gap_act - M_OFF if gap_act > M_OFF else 0
            scaled = above >> 4
            omega = 255 if scaled > 255 else scaled
        prev_y = y_bit

    out = bytearray()
    for i in range(16):
        out.extend((x[i], r[i], e[i], w[i]))
    out.extend(pool)
    out.extend(base)
    for i in range(8):
        out.extend(tables[i])
    for ev in err_ewma:
        out.extend(struct.pack("<H", ev))
    out.extend((em_hist, prev_y, best_lag, cand_lag, active_lag, lock_streak, omega, 0))
    out.extend(struct.pack("<I", tick))
    return bytes(out), active_lag, omega


def pcm_rms(gb):
    arr = gb.sound.ndarray
    if arr is None or arr.size == 0:
        return 0.0
    total = 0.0
    for row in arr:
        total += float(row[0]) * float(row[0]) + float(row[1]) * float(row[1])
    return math.sqrt(total / (arr.shape[0] * 2.0))


def check_vram(gb, organism_addr, pred_addr, diag):
    if gb.memory[0xFF4F] & 1:
        raise ValueError("Renderer left VRAM attribute bank selected")
    base = 0x9C00 if gb.memory[0xFF40] & 8 else 0x9800
    org = bytes(gb.memory[organism_addr:organism_addr + 64])
    omega = gb.memory[pred_addr + 58]
    if diag:
        rows = (
            (5, [1 + (org[4 * i] >> 5) for i in range(16)]),
            (7, [1 + (org[4 * i + 1] >> 5) for i in range(16)]),
            (9, [1 + (org[4 * i + 2] >> 5) for i in range(16)]),
            (11, [9 + ((org[4 * i + 3] - 8) // 6) for i in range(16)]),
        )
        for y, expected in rows:
            begin = base + y * 32 + 2
            if list(gb.memory[begin:begin + 16]) != expected:
                raise ValueError(f"Diagnostic VRAM mismatch on row {y}")
    else:
        for i in range(16):
            exp_cell = 1 + (org[4 * i] >> 5)
            exp_edge = 9 + ((org[4 * i + 3] - 8) // 6)
            if gb.memory[base + RING_Y[i] * 32 + RING_X[i]] != exp_cell:
                raise ValueError(f"Ring cell VRAM mismatch at cell {i}")
            if gb.memory[base + EDGE_Y[i] * 32 + EDGE_X[i]] != exp_edge:
                raise ValueError(f"Ring edge VRAM mismatch at cell {i}")
        exp_halo = 0 if omega == 0 else 1 + (omega >> 5)
        for hx, hy in zip(HALO_X, HALO_Y):
            if gb.memory[base + hy * 32 + hx] != exp_halo:
                raise ValueError("Omega halo VRAM mismatch")


def run_budget_probe(rom_path, native_bin, pattern):
    cart = rom_path.read_bytes()
    if (len(cart), cart[0x143], cart[0x147:0x14A]) != (32768, 0xC0, bytes(3)):
        raise ValueError("Unexpected CGB cartridge header")
    gb = PyBoy(str(rom_path), symbols=str(rom_path.with_suffix(".sym")),
               window="null", cgb=True, sound_emulated=True, log_level="ERROR")
    try:
        gb.set_emulation_speed(0)
        addr = lambda name: gb.symbol_lookup(name)[1]
        top = addr(".STACK")
        bank_start = 0xD000
        static_end = addr("s__HEAP_END")
        if not (static_end < bank_start and top == 0xE000):
            raise RuntimeError("Unexpected stack/data layout")
        ready = addr("_p09_ready")
        parity_buf = addr("_p09_parity_buf")
        organism = addr("_p09_organism")
        pred = addr("_p09_pred")
        view_diag = addr("_p09_view_diag")

        code_start = addr(".code_start")
        load_sp = b"\x31" + top.to_bytes(2, "little")
        armed = cart.index(load_sp, code_start, code_start + 32) + len(load_sp)

        fns = ("e2_step", "e2_env_apply", "e5_closed_loop_step", "p09_render", "p09_audio_step")
        starts = {}
        return_hooks = set()
        costs = {f: [] for f in fns}
        interrupted = {f: 0 for f in fns}
        intervals = []
        prev_entry = None
        painted = False
        tile_checks = 0
        wave_checks = 0

        def on_sp_init(_):
            nonlocal painted
            if gb.register_file.SP != top:
                raise RuntimeError("Unexpected initial SP")
            gb.memory[bank_start:top] = bytes([pattern]) * (top - bank_start)
            painted = True

        def leave(name):
            nonlocal tile_checks, wave_checks
            if name not in starts:
                return
            start = starts.pop(name)
            costs[name].append(gb._cycles() - start)
            if name == "p09_render":
                check_vram(gb, organism, pred, gb.memory[view_diag])
                tile_checks += 1
            elif name == "p09_audio_step":
                org = bytes(gb.memory[organism:organism + 64])
                exp_wave = bytes(((org[4 * i] >> 4) << 4) | (org[4 * i] >> 4) for i in range(16))
                if bytes(gb.memory[0xFF30:0xFF40]) == exp_wave:
                    wave_checks += 1

        def enter(name):
            nonlocal prev_entry
            if not gb.memory[ready] or len(costs["p09_audio_step"]) >= 64:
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

        gb.hook_register(0, armed, on_sp_init, None)
        for name in fns:
            gb.hook_register(0, addr("_" + name), enter, name)
        gb.hook_register(0, 0x40, on_vbl, None)

        for _ in range(700):
            gb.tick(1, False, True)
            if gb.memory[ready] == 1:
                break
        else:
            raise TimeoutError("Boot parity did not complete")

        if not painted or (gb.memory[0xFF4D] & 0x80):
            raise RuntimeError("Invalid speed or stack setup")

        dump = bytes(gb.memory[parity_buf:parity_buf + PARITY_BYTES])
        if dump != native_bin:
            raise ValueError("Emulator PASS 09 parity dump differs from native C99")

        # 64 paced ticks in organic view (clean cadence measurement)
        rms_active = []
        for _ in range(500):
            gb.tick(1, False, True)
            n = len(costs["p09_audio_step"])
            if 4 <= n <= 20:
                rms_active.append(pcm_rms(gb))
            if n >= 64:
                break
        else:
            raise TimeoutError("Did not complete 64 paced ticks")

        # Verify SELECT toggles cleanly to diagnostic view and passes VRAM check
        gb.button_press("select")
        for _ in range(12):
            gb.tick(1, False, True)
        gb.button_release("select")
        for _ in range(12):
            gb.tick(1, False, True)
        if gb.memory[view_diag] != 1:
            raise RuntimeError("SELECT did not switch to diagnostic view")
        check_vram(gb, organism, pred, 1)

        # Test B mute control
        gb.button_press("b")
        for _ in range(12):
            gb.tick(1, False, True)
        gb.button_release("b")
        for _ in range(12):
            gb.tick(1, False, True)
        nr51_muted = gb.memory[0xFF25]
        rms_muted = max(pcm_rms(gb) for _ in range(1))
        for _ in range(6):
            gb.tick(1, False, True)
            rms_muted = max(rms_muted, pcm_rms(gb))
        if nr51_muted != 0x00 or rms_muted != 0.0:
            raise RuntimeError(f"Mute failed: NR51={nr51_muted:#x} rms={rms_muted}")

        mark = next((bank_start + i for i, v in enumerate(gb.memory[bank_start:top])
                     if v != pattern), top)
        if mark == bank_start:
            raise RuntimeError("Stack watermark reached bottom of RAM bank")
        stack_depth = top - min(mark, gb.register_file.SP)

        frame_gaps, cycle_gaps = zip(*intervals)
        per_tick_total = [
            sum(costs[f][i] for f in fns) for i in range(64)
        ]
        return {
            "rom_sha256": hashlib.sha256(cart).hexdigest(),
            "parity_sha256": hashlib.sha256(dump).hexdigest(),
            "parity_bytes": len(dump),
            "boot_active_lag": dump[136],
            "boot_omega": dump[138],
            "initial_sp": f"{top:04X}",
            "static_end": f"{static_end:04X}",
            "stack_written_bytes": stack_depth,
            "paced_ticks": 64,
            "vram_tile_checks": tile_checks,
            "wave_ram_checks": wave_checks,
            "select_view_toggle_ok": True,
            "mute_nr51": nr51_muted,
            "mute_rms": rms_muted,
            "active_rms_mean": round(sum(rms_active) / len(rms_active), 3),
            "intervals": len(intervals),
            "frames_min_max": [min(frame_gaps), max(frame_gaps)],
            "interval_t_cycles_min_max": [min(cycle_gaps), max(cycle_gaps)],
            "ticks_per_second": round(len(intervals) * 4194304 / sum(cycle_gaps), 5),
            "t_cycles": {
                f: {
                    "min": min(costs[f]),
                    "max": max(costs[f]),
                    "mean": round(sum(costs[f]) / len(costs[f]), 1),
                }
                for f in fns
            },
            "total_per_tick_t_cycles": {
                "min": min(per_tick_total),
                "max": max(per_tick_total),
                "mean": round(sum(per_tick_total) / len(per_tick_total), 1),
                "pct_of_6_frames_max": round(100.0 * max(per_tick_total) / 421344.0, 2),
            },
            "vblank_during_call": interrupted,
        }
    finally:
        gb.stop(save=False)


def run_regime_signatures(rom_path):
    """Compare live VRAM & APU/PCM signatures across reactive-d3, replay-exact, and famine."""
    def run_session(mode, tape_in=None):
        gb = PyBoy(str(rom_path), symbols=str(rom_path.with_suffix(".sym")),
                   window="null", cgb=True, sound_emulated=True, log_level="ERROR")
        try:
            gb.set_emulation_speed(0)
            addr = lambda name: gb.symbol_lookup(name)[1]
            ready = addr("_p09_ready")
            organism = addr("_p09_organism")
            pred = addr("_p09_pred")
            for _ in range(700):
                gb.tick(1, False, True)
                if gb.memory[ready] == 1:
                    break

            rng_src = ((801 * 0xC2B2AE35) & 0xFFFFFFFF) ^ 0x99AABBCC
            ext_hist = 0
            ext_prev_y = 0
            tape = []
            step_idx = [0]
            desired_a = [0]
            offset = 17 if mode == "replay-exact" else 0
            target_ticks = 220 if mode in ("reactive-d3", "replay-exact") else 32
            samples = []
            in_audio = [False]

            if mode == "famine":
                gb.button_press("down")

            def on_audio_done(_):
                if not in_audio[0]:
                    return
                in_audio[0] = False
                t = step_idx[0]
                step_idx[0] += 1
                org = bytes(gb.memory[organism:organism + 64])
                em = 1 if org[4 * 8] >= 84 else 0
                nonlocal rng_src, ext_hist, ext_prev_y
                ext_hist = ((ext_hist << 1) | em) & 0xFF

                if mode == "reactive-d3":
                    rng_src = xorshift32(rng_src)
                    roll = (rng_src >> 24) & 255
                    if roll < 128:
                        y_next = (ext_hist >> 2) & 1  # read on next tick => effective lag 3
                    elif roll < 224:
                        y_next = ext_prev_y
                    else:
                        y_next = roll & 1
                    ext_prev_y = y_next
                    tape.append(y_next)
                    desired_a[0] = y_next
                elif mode == "replay-exact":
                    if t >= offset and (t - offset) < len(tape_in):
                        desired_a[0] = tape_in[t - offset]
                    else:
                        desired_a[0] = 0

                if t >= target_ticks + offset - 32:
                    base = 0x9C00 if gb.memory[0xFF40] & 8 else 0x9800
                    halo = gb.memory[base + HALO_Y[0] * 32 + HALO_X[0]]
                    nr10 = gb.memory[0xFF10] & 0x7F
                    nr11_duty = (gb.memory[0xFF11] >> 6) & 3
                    nr22_vol = (gb.memory[0xFF17] >> 4) & 0xF
                    nr32_lvl = (gb.memory[0xFF1C] >> 5) & 3
                    nr52 = gb.memory[0xFF26]
                    mean_e = sum(org[4 * i + 2] for i in range(16)) / 16.0
                    samples.append({
                        "active_lag": gb.memory[pred + 56],
                        "omega": gb.memory[pred + 58],
                        "halo_tile": halo,
                        "nr10_sweep": nr10,
                        "nr11_duty": nr11_duty,
                        "nr22_vol": nr22_vol,
                        "nr32_lvl": nr32_lvl,
                        "nr52": nr52,
                        "mean_e": mean_e,
                    })

            audio_addr = addr("_p09_audio_step")
            ret_hooks = set()
            def on_audio_enter(_):
                in_audio[0] = True
                sp = gb.register_file.SP
                ret_addr = gb.memory[sp] | (gb.memory[sp + 1] << 8)
                if ret_addr not in ret_hooks:
                    gb.hook_register(0, ret_addr, on_audio_done, None)
                    ret_hooks.add(ret_addr)

            gb.hook_register(0, audio_addr, on_audio_enter, None)

            pcm_vals = []
            cur_a = 0
            while step_idx[0] < target_ticks + offset:
                if desired_a[0] != cur_a:
                    if desired_a[0]:
                        gb.button_press("a")
                    else:
                        gb.button_release("a")
                    cur_a = desired_a[0]
                gb.tick(1, False, True)
                if step_idx[0] >= target_ticks + offset - 32:
                    pcm_vals.append(pcm_rms(gb))

            n = len(samples)
            return {
                "final_active_lag": samples[-1]["active_lag"],
                "omega_mean": round(sum(s["omega"] for s in samples) / n, 2),
                "halo_tile_mean": round(sum(s["halo_tile"] for s in samples) / n, 2),
                "nr10_sweep_nonzero_frac": round(sum(1 for s in samples if s["nr10_sweep"] > 0) / n, 3),
                "nr11_duty_mean": round(sum(s["nr11_duty"] for s in samples) / n, 3),
                "nr22_vol_mean": round(sum(s["nr22_vol"] for s in samples) / n, 3),
                "mean_e_end": round(samples[-1]["mean_e"], 2),
                "pcm_rms_mean": round(sum(pcm_vals) / len(pcm_vals), 3),
            }, tape
        finally:
            gb.stop(save=False)

    sig_reactive, tape = run_session("reactive-d3")
    sig_replay, _ = run_session("replay-exact", tape_in=tape)
    sig_famine, _ = run_session("famine")
    return {
        "reactive_d3": sig_reactive,
        "replay_exact": sig_replay,
        "famine": sig_famine,
        "tape_len": len(tape),
        "tape_sha256": hashlib.sha256(bytes(tape)).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("native_bin", type=Path)
    parser.add_argument("out_json", type=Path)
    args = parser.parse_args()

    native = args.native_bin.read_bytes()
    py_ref, boot_lag, boot_omega = py_boot_reference()
    if native != py_ref:
        raise ValueError("Native C99 PASS 09 parity dump disagrees with independent Python reference")
    if boot_lag != 3 or boot_omega == 0:
        raise RuntimeError(f"Expected locked closed-loop boot parity, got lag={boot_lag} omega={boot_omega}")

    res_55 = run_budget_probe(args.rom, native, 0x55)
    res_aa = run_budget_probe(args.rom, native, 0xAA)
    if res_55 != res_aa:
        raise RuntimeError("Dual stack sentinel runs (0x55 vs 0xAA) disagreed")

    sigs = run_regime_signatures(args.rom)
    res_55["regime_signatures"] = sigs

    r, rp, fm = sigs["reactive_d3"], sigs["replay_exact"], sigs["famine"]
    res_55["criteria"] = {
        "parity_3way_144B": True,
        "reactive_sweep_and_halo_active": (r["nr10_sweep_nonzero_frac"] > 0.5 and r["halo_tile_mean"] > 0.0),
        "replay_sweep_and_halo_silent": (rp["nr10_sweep_nonzero_frac"] == 0.0 and rp["halo_tile_mean"] == 0.0),
        "famine_ch2_vol_drops": (fm["nr22_vol_mean"] < rp["nr22_vol_mean"]),
        "mute_exact_zero_pcm": (res_55["mute_nr51"] == 0 and res_55["mute_rms"] == 0.0),
        "cpu_le_55pct": (res_55["total_per_tick_t_cycles"]["pct_of_6_frames_max"] <= 55.0),
        "vram_64_of_64": (res_55["vram_tile_checks"] == 64),
    }

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(res_55, indent=2) + "\n", encoding="ascii")
    print(json.dumps(res_55, indent=2))


if __name__ == "__main__":
    main()
