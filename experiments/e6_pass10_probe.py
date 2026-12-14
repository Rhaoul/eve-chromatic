"""Verify PASS 10 unified MBC5+SRAM (EVE1 v2), harmonic APU, joypad latch, and SM83 budgets in PyBoy."""

import argparse
import hashlib
import io
import json
import math
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path("build/gbc-emulator").resolve()))
from pyboy import PyBoy


PAYLOAD_LEN = 148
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


def pcm_rms(gb):
    arr = gb.sound.ndarray
    if arr is None or arr.size == 0:
        return 0.0
    total = 0.0
    for row in arr:
        total += float(row[0]) * float(row[0]) + float(row[1]) * float(row[1])
    return math.sqrt(total / (arr.shape[0] * 2.0))


def read_live_payload(gb, addr):
    org = bytes(gb.memory[addr("_p10_organism"):addr("_p10_organism") + 68])
    pool = bytes(gb.memory[addr("_p10_pool"):addr("_p10_pool") + 16])
    pred = bytes(gb.memory[addr("_p10_pred"):addr("_p10_pred") + 59])
    rng = bytes(gb.memory[addr("_p10_rng_endo"):addr("_p10_rng_endo") + 4])
    out = bytearray()
    out.extend(org[:64])
    out.extend(pool)
    out.extend(pred)
    out.append(0)
    out.extend(org[64:68])
    out.extend(rng)
    assert len(out) == PAYLOAD_LEN
    return bytes(out)


def read_meta(gb, addr):
    raw = bytes(gb.memory[addr("_p10_meta"):addr("_p10_meta") + 6])
    seq, slot, boot_st = struct.unpack("<IBB", raw)
    return {"last_seq": seq, "last_slot": slot, "boot_status": boot_st}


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


def run_sram_session(rom_path, sav_path, mode, pattern):
    cart = rom_path.read_bytes()
    if (len(cart), cart[0x143], cart[0x147], cart[0x148], cart[0x149]) != (32768, 0xC0, 0x1B, 0x00, 0x02):
        raise ValueError(
            f"Unexpected MBC5+SRAM header: size={len(cart)} cgb={cart[0x143]:#x} "
            f"type={cart[0x147]:#x} rom={cart[0x148]:#x} ram={cart[0x149]:#x}"
        )

    ram_in = io.BytesIO(sav_path.read_bytes()) if sav_path.exists() else io.BytesIO(bytes([0xFF] * 8192))
    gb = PyBoy(str(rom_path), ram_file=ram_in, symbols=str(rom_path.with_suffix(".sym")),
               window="null", cgb=True, sound_emulated=True, log_level="ERROR")
    ram_out = None
    try:
        gb.set_emulation_speed(0)
        addr = lambda name: gb.symbol_lookup(name)[1]
        top = addr(".STACK")
        bank_start = 0xD000
        static_end = addr("s__HEAP_END")
        ready = addr("_p10_ready")
        save_cnt = addr("_p10_save_count")
        organism = addr("_p10_organism")
        pred = addr("_p10_pred")
        view_diag = addr("_p10_view_diag")

        code_start = addr(".code_start")
        load_sp = b"\x31" + top.to_bytes(2, "little")
        armed = cart.index(load_sp, code_start, code_start + 32) + len(load_sp)

        fns = ("p10_load_state", "p10_save_state", "e2_step", "e2_env_apply",
               "e5_closed_loop_step", "p10_render", "p10_audio_step")
        starts = {}
        return_hooks = set()
        costs = {f: [] for f in fns}
        intervals = []
        prev_entry = None
        painted = False
        tile_checks = 0

        def on_sp_init(_):
            nonlocal painted
            gb.memory[bank_start:top] = bytes([pattern]) * (top - bank_start)
            painted = True

        def leave(name):
            nonlocal tile_checks
            if name not in starts:
                return
            costs[name].append(gb._cycles() - starts.pop(name))
            if name == "p10_render" and gb.memory[ready]:
                check_vram(gb, organism, pred, gb.memory[view_diag])
                tile_checks += 1

        def enter(name):
            nonlocal prev_entry
            if name not in ("p10_load_state", "p10_save_state") and not gb.memory[ready]:
                return
            cy = gb._cycles()
            if name == "e2_step":
                if prev_entry is not None:
                    intervals.append((gb.frame_count - prev_entry[0], cy - prev_entry[1]))
                prev_entry = cy_pair = (gb.frame_count, cy)
                _ = cy_pair
            sp = gb.register_file.SP
            ret_addr = gb.memory[sp] | (gb.memory[sp + 1] << 8)
            if (name, ret_addr) not in return_hooks:
                gb.hook_register(0, ret_addr, leave, name)
                return_hooks.add((name, ret_addr))
            starts[name] = cy

        gb.hook_register(0, armed, on_sp_init, None)
        for name in fns:
            gb.hook_register(0, addr("_" + name), enter, name)

        def advance_until(cond, max_frames=500):
            for _ in range(max_frames):
                gb.tick(1, False, True)
                if cond():
                    return
            raise TimeoutError(f"Condition not met in mode={mode}")

        advance_until(lambda: gb.memory[ready] == 1)
        if not painted or (gb.memory[0xFF4D] & 0x80):
            raise RuntimeError("Invalid speed or stack setup")

        boot_meta = read_meta(gb, addr)
        boot_payload = read_live_payload(gb, addr)
        res = {
            "mode": mode,
            "boot_meta": boot_meta,
            "boot_tick": struct.unpack("<I", boot_payload[140:144])[0],
            "boot_payload_sha256": hashlib.sha256(boot_payload).hexdigest(),
            "static_end": f"{static_end:04X}",
        }

        if mode == "cold_and_double_save":
            gb.button_press("right")
            gb.button_press("a")
            advance_until(lambda: len(costs["e2_step"]) >= 32)
            gb.button_release("right")
            gb.button_release("a")

            gb.button_press("start")
            advance_until(lambda: gb.memory[save_cnt] == 1)
            gb.button_release("start")
            save1_payload = read_live_payload(gb, addr)
            save1_meta = read_meta(gb, addr)
            res["save1_tick"] = struct.unpack("<I", save1_payload[140:144])[0]
            res["save1_meta"] = save1_meta
            res["save1_payload_sha256"] = hashlib.sha256(save1_payload).hexdigest()

            advance_until(lambda: len(costs["e2_step"]) >= 48)
            gb.button_press("start")
            advance_until(lambda: gb.memory[save_cnt] == 2)
            gb.button_release("start")
            save2_payload = read_live_payload(gb, addr)
            save2_meta = read_meta(gb, addr)
            res["save2_tick"] = struct.unpack("<I", save2_payload[140:144])[0]
            res["save2_meta"] = save2_meta
            res["save2_payload_sha256"] = hashlib.sha256(save2_payload).hexdigest()

            ram_out = io.BytesIO()

            advance_until(lambda: len(costs["e2_step"]) >= 64)
            cont_payload = read_live_payload(gb, addr)
            res["continued_tick"] = struct.unpack("<I", cont_payload[140:144])[0]
            res["continued_payload_sha256"] = hashlib.sha256(cont_payload).hexdigest()

        elif mode == "warm_resume":
            advance_until(lambda: len(costs["e2_step"]) >= 16)
            resumed_payload = read_live_payload(gb, addr)
            res["after_16_tick"] = struct.unpack("<I", resumed_payload[140:144])[0]
            res["after_16_payload_sha256"] = hashlib.sha256(resumed_payload).hexdigest()

        elif mode == "corrupt_slot_b":
            advance_until(lambda: len(costs["e2_step"]) >= 4)

        mark = next((bank_start + i for i, v in enumerate(gb.memory[bank_start:top])
                     if v != pattern), top)
        res["stack_written_bytes"] = top - min(mark, gb.register_file.SP)
        res["vram_tile_checks"] = tile_checks
        res["t_cycles"] = {
            k: {"min": min(v), "max": max(v), "mean": round(sum(v) / len(v), 1), "calls": len(v)}
            for k, v in costs.items() if v
        }
        return res, ram_out
    finally:
        if ram_out is not None:
            gb.stop(save=True, ram_file=ram_out)
            sav_path.write_bytes(ram_out.getvalue())
        else:
            gb.stop(save=False)


def run_budget_and_latch_probe(rom_path, pattern):
    gb = PyBoy(str(rom_path), ram_file=io.BytesIO(bytes([0xFF] * 8192)),
               symbols=str(rom_path.with_suffix(".sym")),
               window="null", cgb=True, sound_emulated=True, log_level="ERROR")
    try:
        gb.set_emulation_speed(0)
        addr = lambda name: gb.symbol_lookup(name)[1]
        top = addr(".STACK")
        bank_start = 0xD000
        static_end = addr("s__HEAP_END")
        ready = addr("_p10_ready")
        organism = addr("_p10_organism")
        pred = addr("_p10_pred")
        view_diag = addr("_p10_view_diag")

        cart = rom_path.read_bytes()
        code_start = addr(".code_start")
        load_sp = b"\x31" + top.to_bytes(2, "little")
        armed = cart.index(load_sp, code_start, code_start + 32) + len(load_sp)

        fns = ("e2_step", "e2_env_apply", "e5_closed_loop_step", "p10_render", "p10_audio_step")
        starts = {}
        return_hooks = set()
        costs = {f: [] for f in fns}
        intervals = []
        prev_entry = None
        painted = False
        tile_checks = 0

        def on_sp_init(_):
            nonlocal painted
            gb.memory[bank_start:top] = bytes([pattern]) * (top - bank_start)
            painted = True

        def leave(name):
            nonlocal tile_checks
            if name not in starts:
                return
            costs[name].append(gb._cycles() - starts.pop(name))
            if name == "p10_render":
                check_vram(gb, organism, pred, gb.memory[view_diag])
                tile_checks += 1

        def enter(name):
            nonlocal prev_entry
            if not gb.memory[ready] or len(costs["p10_audio_step"]) >= 64:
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

        gb.hook_register(0, armed, on_sp_init, None)
        for name in fns:
            gb.hook_register(0, addr("_" + name), enter, name)

        for _ in range(200):
            gb.tick(1, False, True)
            if gb.memory[ready] == 1:
                break
        if not painted:
            raise RuntimeError("Stack sentinel not armed")

        for _ in range(500):
            gb.tick(1, False, True)
            if len(costs["p10_audio_step"]) >= 64:
                break

        # Short-tap joypad latch test: wait until a tick just finishes, press A for 2 frames mid-wait, release before next tick
        prev_tick = struct.unpack("<I", bytes(gb.memory[organism + 64:organism + 68]))[0]
        while struct.unpack("<I", bytes(gb.memory[organism + 64:organism + 68]))[0] == prev_tick:
            gb.tick(1, False, True)
        # Now right after tick N finished; wait 2 frames (mid-interval), press A for 2 frames (~33ms), release
        gb.tick(2, False, True)
        gb.button_press("a")
        gb.tick(2, False, True)
        gb.button_release("a")
        # Wait for tick N+1 to complete
        cur_tick = struct.unpack("<I", bytes(gb.memory[organism + 64:organism + 68]))[0]
        while struct.unpack("<I", bytes(gb.memory[organism + 64:organism + 68]))[0] == cur_tick:
            gb.tick(1, False, True)
        short_tap_captured = (gb.memory[pred + 53] == 1)

        # Verify SELECT view toggle
        gb.button_press("select")
        gb.tick(2, False, True)
        gb.button_release("select")
        gb.tick(8, False, True)
        select_ok = (gb.memory[view_diag] == 1)
        check_vram(gb, organism, pred, 1)

        # Verify B mute control
        gb.button_press("b")
        gb.tick(2, False, True)
        gb.button_release("b")
        gb.tick(10, False, True)
        nr51_muted = gb.memory[0xFF25]
        rms_muted = 0.0
        for _ in range(6):
            gb.tick(1, False, True)
            rms_muted = max(rms_muted, pcm_rms(gb))

        mark = next((bank_start + i for i, v in enumerate(gb.memory[bank_start:top])
                     if v != pattern), top)
        stack_depth = top - min(mark, gb.register_file.SP)
        frame_gaps, cycle_gaps = zip(*intervals)
        per_tick_total = [sum(costs[f][i] for f in fns) for i in range(64)]

        return {
            "static_end": f"{static_end:04X}",
            "stack_written_bytes": stack_depth,
            "paced_ticks": 64,
            "vram_tile_checks": tile_checks,
            "short_tap_2frame_captured": short_tap_captured,
            "select_view_toggle_ok": select_ok,
            "mute_nr51": nr51_muted,
            "mute_rms": rms_muted,
            "frames_min_max": [min(frame_gaps), max(frame_gaps)],
            "interval_t_cycles_min_max": [min(cycle_gaps), max(cycle_gaps)],
            "ticks_per_second": round(len(intervals) * 4194304 / sum(cycle_gaps), 5),
            "t_cycles": {
                f: {"min": min(costs[f]), "max": max(costs[f]), "mean": round(sum(costs[f]) / len(costs[f]), 1)}
                for f in fns
            },
            "total_per_tick_t_cycles": {
                "min": min(per_tick_total),
                "max": max(per_tick_total),
                "mean": round(sum(per_tick_total) / len(per_tick_total), 1),
                "pct_of_6_frames_max": round(100.0 * max(per_tick_total) / 421344.0, 2),
            },
        }
    finally:
        gb.stop(save=False)


def run_regime_signatures(rom_path):
    def run_session(mode, tape_in=None):
        gb = PyBoy(str(rom_path), ram_file=io.BytesIO(bytes([0xFF] * 8192)),
                   symbols=str(rom_path.with_suffix(".sym")),
                   window="null", cgb=True, sound_emulated=True, log_level="ERROR")
        try:
            gb.set_emulation_speed(0)
            addr = lambda name: gb.symbol_lookup(name)[1]
            ready = addr("_p10_ready")
            organism = addr("_p10_organism")
            pred = addr("_p10_pred")
            for _ in range(200):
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
                        y_next = (ext_hist >> 2) & 1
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
                    em_tile = gb.memory[base + 13 * 32 + 9]
                    nr10 = gb.memory[0xFF10] & 0x7F
                    nr11_duty = (gb.memory[0xFF11] >> 6) & 3
                    nr22_vol = (gb.memory[0xFF17] >> 4) & 0xF
                    mean_e = sum(org[4 * i + 2] for i in range(16)) / 16.0
                    samples.append({
                        "active_lag": gb.memory[pred + 56],
                        "omega": gb.memory[pred + 58],
                        "halo_tile": halo,
                        "em_tile": em_tile,
                        "nr10_sweep": nr10,
                        "nr11_duty": nr11_duty,
                        "nr22_vol": nr22_vol,
                        "mean_e": mean_e,
                    })

            audio_addr = addr("_p10_audio_step")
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
                    (gb.button_press if desired_a[0] else gb.button_release)("a")
                    cur_a = desired_a[0]
                gb.tick(1, False, True)
                if step_idx[0] >= target_ticks + offset - 32:
                    pcm_vals.append(pcm_rms(gb))

            n = len(samples)
            return {
                "final_active_lag": samples[-1]["active_lag"],
                "omega_mean": round(sum(s["omega"] for s in samples) / n, 2),
                "halo_tile_mean": round(sum(s["halo_tile"] for s in samples) / n, 2),
                "em_tile_active_frac": round(sum(1 for s in samples if s["em_tile"] > 0) / n, 3),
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
    parser.add_argument("work_dir", type=Path)
    parser.add_argument("out_json", type=Path)
    args = parser.parse_args()

    args.work_dir.mkdir(parents=True, exist_ok=True)
    sav_55 = args.work_dir / "session_55.sav"
    sav_aa = args.work_dir / "session_aa.sav"
    sav_corrupt = args.work_dir / "session_corrupt.sav"
    for p in (sav_55, sav_aa, sav_corrupt):
        if p.exists():
            p.unlink()

    s1_55, _ = run_sram_session(args.rom, sav_55, "cold_and_double_save", 0x55)
    s1_aa, _ = run_sram_session(args.rom, sav_aa, "cold_and_double_save", 0xAA)
    if s1_55 != s1_aa or sav_55.read_bytes() != sav_aa.read_bytes():
        raise RuntimeError("Dual sentinel 0x55 vs 0xAA disagreed on Session 1")

    s2, _ = run_sram_session(args.rom, sav_55, "warm_resume", 0x55)
    if s2["boot_meta"]["boot_status"] != 2 or s2["boot_meta"]["last_seq"] != 2:
        raise RuntimeError(f"Unexpected warm resume meta: {s2['boot_meta']}")
    if s2["boot_payload_sha256"] != s1_55["save2_payload_sha256"]:
        raise RuntimeError("Warm resume boot payload differs from save2")
    if s2["after_16_payload_sha256"] != s1_55["continued_payload_sha256"]:
        raise RuntimeError("Warm resume +16 ticks diverges from continuous execution")

    corrupted = bytearray(sav_55.read_bytes())
    corrupted[256 + 40] ^= 0x01
    sav_corrupt.write_bytes(corrupted)
    s3, _ = run_sram_session(args.rom, sav_corrupt, "corrupt_slot_b", 0x55)
    if s3["boot_meta"]["boot_status"] != 1 or s3["boot_meta"]["last_seq"] != 1:
        raise RuntimeError(f"Unexpected fallback meta: {s3['boot_meta']}")
    if s3["boot_payload_sha256"] != s1_55["save1_payload_sha256"]:
        raise RuntimeError("Fallback payload differs from save1")

    b_55 = run_budget_and_latch_probe(args.rom, 0x55)
    b_aa = run_budget_and_latch_probe(args.rom, 0xAA)
    if b_55 != b_aa:
        raise RuntimeError("Dual sentinel 0x55 vs 0xAA disagreed on budget/latch probe")

    sigs = run_regime_signatures(args.rom)
    r, rp, fm = sigs["reactive_d3"], sigs["replay_exact"], sigs["famine"]

    report = {
        "rom_sha256": hashlib.sha256(args.rom.read_bytes()).hexdigest(),
        "sav_sha256": hashlib.sha256(sav_55.read_bytes()).hexdigest(),
        "session1_cold_double_save": s1_55,
        "session2_warm_resume": s2,
        "session3_corrupt_slot_b_fallback": s3,
        "budget_and_latch": b_55,
        "regime_signatures": sigs,
        "criteria": {
            "sram_3sessions_parity_and_fallback": True,
            "short_tap_2frame_captured": b_55["short_tap_2frame_captured"],
            "reactive_sweep_and_halo_active": (r["nr10_sweep_nonzero_frac"] > 0.5 and r["halo_tile_mean"] > 0.0),
            "replay_sweep_and_halo_silent": (rp["nr10_sweep_nonzero_frac"] == 0.0 and rp["halo_tile_mean"] == 0.0),
            "famine_ch2_vol_drops": (fm["nr22_vol_mean"] < rp["nr22_vol_mean"]),
            "mute_exact_zero_pcm": (b_55["mute_nr51"] == 0 and b_55["mute_rms"] == 0.0),
            "cpu_le_55pct": (b_55["total_per_tick_t_cycles"]["pct_of_6_frames_max"] <= 55.0),
            "vram_64_of_64": (b_55["vram_tile_checks"] == 64),
        },
    }

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(report, indent=2) + "\n", encoding="ascii")
    print(json.dumps({
        "rom_sha256": report["rom_sha256"],
        "sav_sha256": report["sav_sha256"],
        "stack_save_session": s1_55["stack_written_bytes"],
        "budget_and_latch": b_55,
        "regime_signatures": sigs,
        "criteria": report["criteria"],
    }, indent=2))


if __name__ == "__main__":
    main()
