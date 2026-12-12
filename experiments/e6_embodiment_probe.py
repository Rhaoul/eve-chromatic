"""Verify E6 (Embodiment) MBC5+SRAM persistence across 3 PyBoy sessions + budgets."""

import argparse
import hashlib
import io
import json
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path("build/gbc-emulator").resolve()))
from pyboy import PyBoy


def read_state_snapshot(gb, addr):
    org = bytes(gb.memory[addr("_e6_organism"):addr("_e6_organism") + 68])
    pool = bytes(gb.memory[addr("_e6_pool"):addr("_e6_pool") + 16])
    pred = bytes(gb.memory[addr("_e6_pred"):addr("_e6_pred") + 73])
    rng = bytes(gb.memory[addr("_e6_rng_endo"):addr("_e6_rng_endo") + 4])
    meta = bytes(gb.memory[addr("_e6_meta"):addr("_e6_meta") + 6])
    tick = struct.unpack("<I", org[64:68])[0]
    last_seq, last_slot, boot_status = struct.unpack("<IBB", meta)
    return {
        "blob": org + pool + pred + rng,
        "tick": tick,
        "last_seq": last_seq,
        "last_slot": last_slot,
        "boot_status": boot_status,
    }


def run_session(rom_path, sav_path, mode, pattern=0x55):
    cart = rom_path.read_bytes()
    # Verify CGB-only (0xC0), MBC5+RAM+BATTERY (0x1B), 32KiB ROM (0x00), 8KiB SRAM (0x02)
    if (len(cart), cart[0x143], cart[0x147], cart[0x148], cart[0x149]) != (32768, 0xC0, 0x1B, 0x00, 0x02):
        raise ValueError(
            f"Unexpected MBC5+SRAM header: len={len(cart)} cgb={cart[0x143]:02X} "
            f"type={cart[0x147]:02X} rom={cart[0x148]:02X} ram={cart[0x149]:02X}"
        )

    ram_in = io.BytesIO(sav_path.read_bytes()) if sav_path.exists() else io.BytesIO(bytes([0xFF] * 8192))
    gb = PyBoy(str(rom_path), ram_file=ram_in, symbols=str(rom_path.with_suffix(".sym")),
               window="null", cgb=True, sound_emulated=False, log_level="ERROR")
    ram_out = None
    try:
        gb.set_emulation_speed(0)

        addr = lambda name: gb.symbol_lookup(name)[1]
        top = addr(".STACK")
        bank_start = 0xD000
        static_end = addr("s__HEAP_END")
        ready = addr("_e6_ready")
        save_cnt = addr("_e6_save_count")
        organism = addr("_e6_organism")

        code_start = addr(".code_start")
        load_sp = b"\x31" + top.to_bytes(2, "little")
        armed = cart.index(load_sp, code_start, code_start + 32) + len(load_sp)

        starts = {}
        return_hooks = set()
        costs = {"e6_load_state": [], "e6_save_state": [], "e2_step": [], "e5_online_step": [], "e2_render": []}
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
            if name == "e2_render" and gb.memory[ready]:
                if gb.memory[0xFF4F] & 1:
                    raise ValueError("Renderer left VRAM attribute bank selected")
                base = 0x9C00 if gb.memory[0xFF40] & 8 else 0x9800
                org = bytes(gb.memory[organism:organism + 64])
                for y, exp in (
                    (5, [1 + (org[4 * i] >> 5) for i in range(16)]),
                    (7, [1 + (org[4 * i + 1] >> 5) for i in range(16)]),
                    (9, [1 + (org[4 * i + 2] >> 5) for i in range(16)]),
                    (11, [9 + ((org[4 * i + 3] - 8) // 6) for i in range(16)]),
                ):
                    actual = list(gb.memory[base + y * 32 + 2:base + y * 32 + 18])
                    if actual != exp:
                        raise ValueError(f"VRAM mismatch row {y}")
                tile_checks += 1

        def enter(name):
            nonlocal prev_entry
            if name in ("e2_step", "e5_online_step", "e2_render") and not gb.memory[ready]:
                return
            cy = gb._cycles()
            if name == "e2_step":
                if prev_entry is not None:
                    intervals.append(cy - prev_entry)
                prev_entry = cy
            sp = gb.register_file.SP
            ret_addr = gb.memory[sp] | (gb.memory[sp + 1] << 8)
            if (name, ret_addr) not in return_hooks:
                gb.hook_register(0, ret_addr, leave, name)
                return_hooks.add((name, ret_addr))
            starts[name] = cy

        gb.hook_register(0, armed, on_sp_init, None)
        for name in costs:
            gb.hook_register(0, addr("_" + name), enter, name)

        def advance_until(cond, max_frames=400):
            for _ in range(max_frames):
                gb.tick(1, False, False)
                if cond():
                    return
            raise TimeoutError(f"Condition not met in mode={mode}")

        # Boot until e6_ready == 1
        advance_until(lambda: gb.memory[ready] == 1, 200)
        boot_snap = read_state_snapshot(gb, addr)

        result = {"boot": boot_snap, "costs": costs, "static_end": f"{static_end:04X}", "initial_sp": f"{top:04X}"}

        if mode == "session1_save":
            # 32 ticks with RIGHT + A
            gb.button_press("right")
            gb.button_press("a")
            advance_until(lambda: len(costs["e2_step"]) == 32, 300)
            gb.button_release("right")
            gb.button_release("a")
            # Press START to trigger Save 1 (Slot A, seq=1)
            gb.button_press("start")
            advance_until(lambda: gb.memory[save_cnt] == 1, 60)
            gb.button_release("start")
            result["after_save1"] = read_state_snapshot(gb, addr)

            # 16 more ticks
            advance_until(lambda: len(costs["e2_step"]) == 48, 200)
            # Press START to trigger Save 2 (Slot B, seq=2)
            gb.button_press("start")
            advance_until(lambda: gb.memory[save_cnt] == 2, 60)
            gb.button_release("start")
            result["after_save2"] = read_state_snapshot(gb, addr)

            # Capture SRAM file right after Save 2 by running a dedicated stop, or save on exit:
            # We will save SRAM on exit after the 16 continuous ticks (SRAM is NOT modified during those 16 ticks!).
            ram_out = io.BytesIO()

            # Also continue 16 more ticks in this uninterrupted run as continuous reference!
            advance_until(lambda: len(costs["e2_step"]) == 64, 200)
            result["continuous_plus16"] = read_state_snapshot(gb, addr)

        elif mode == "session2_resume":
            # Immediately after boot, verify resumed state, then run 16 ticks (no buttons)
            advance_until(lambda: len(costs["e2_step"]) == 16, 200)
            result["resumed_plus16"] = read_state_snapshot(gb, addr)

        elif mode == "session3_fallback":
            pass

        if not painted:
            raise RuntimeError("Stack sentinel was not painted")
        mark = next((bank_start + i for i, v in enumerate(gb.memory[bank_start:top]) if v != pattern), top)
        result["stack_written_bytes"] = top - min(mark, gb.register_file.SP)
        result["vram_tile_checks"] = tile_checks
        if intervals:
            result["intervals"] = len(intervals)
            result["interval_t_cycles_min_max"] = [min(intervals), max(intervals)]
            result["ticks_per_second"] = round(len(intervals) * 4194304 / sum(intervals), 5)
        return result
    finally:
        if ram_out is not None:
            gb.stop(save=True, ram_file=ram_out)
            sav_path.parent.mkdir(parents=True, exist_ok=True)
            sav_path.write_bytes(ram_out.getvalue())
        else:
            gb.stop(save=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("work_dir", type=Path)
    parser.add_argument("out_json", type=Path)
    args = parser.parse_args()

    args.work_dir.mkdir(parents=True, exist_ok=True)
    sav1 = args.work_dir / "eve_e6.sav"
    sav_corrupt = args.work_dir / "eve_e6_corrupt.sav"
    if sav1.exists():
        sav1.unlink()

    # Session 1 (dual sentinel check on Session 1)
    s1_55 = run_session(args.rom, sav1, "session1_save", 0x55)
    sav1_bytes = sav1.read_bytes()
    sav1.unlink()
    s1_aa = run_session(args.rom, sav1, "session1_save", 0xAA)
    if s1_55["stack_written_bytes"] != s1_aa["stack_written_bytes"] or sav1.read_bytes() != sav1_bytes:
        raise RuntimeError("Dual stack sentinel runs disagreed on Session 1")

    if s1_55["boot"]["boot_status"] != 0:
        raise ValueError(f"Expected COLD_INIT (0), got {s1_55['boot']['boot_status']}")
    if s1_55["after_save1"]["last_seq"] != 1 or s1_55["after_save1"]["last_slot"] != 0:
        raise ValueError("Save 1 did not write Slot A seq 1")
    if s1_55["after_save2"]["last_seq"] != 2 or s1_55["after_save2"]["last_slot"] != 1:
        raise ValueError("Save 2 did not write Slot B seq 2")

    # Session 2: cold restart of PyBoy with sav1 -> must load Slot B (seq=2) and match continuous run!
    s2 = run_session(args.rom, sav1, "session2_resume", 0x55)
    if s2["boot"]["boot_status"] != 2 or s2["boot"]["last_seq"] != 2 or s2["boot"]["last_slot"] != 1:
        raise ValueError(f"Session 2 unexpected boot: {s2['boot']}")
    if s2["boot"]["blob"] != s1_55["after_save2"]["blob"]:
        raise ValueError("Session 2 resumed state differs from Save 2 state")
    if s2["resumed_plus16"]["blob"] != s1_55["continuous_plus16"]["blob"]:
        raise ValueError("Session 2 +16 ticks diverged from continuous uninterrupted run!")

    # Session 3: corrupt 1 byte in Slot B (offset 256 + 40) -> must fall back cleanly to Slot A (seq=1)!
    corrupt = bytearray(sav1_bytes)
    corrupt[256 + 40] ^= 0xFF
    sav_corrupt.write_bytes(bytes(corrupt))
    s3 = run_session(args.rom, sav_corrupt, "session3_fallback", 0x55)
    if s3["boot"]["boot_status"] != 1 or s3["boot"]["last_seq"] != 1 or s3["boot"]["last_slot"] != 0:
        raise ValueError(f"Session 3 fallback failed: {s3['boot']}")
    if s3["boot"]["blob"] != s1_55["after_save1"]["blob"]:
        raise ValueError("Session 3 fallback state differs from Save 1 state!")

    report = {
        "rom_sha256": hashlib.sha256(args.rom.read_bytes()).hexdigest(),
        "sav_bytes": len(sav1_bytes),
        "sav_sha256": hashlib.sha256(sav1_bytes).hexdigest(),
        "initial_sp": s1_55["initial_sp"],
        "static_end": s1_55["static_end"],
        "stack_written_bytes": s1_55["stack_written_bytes"],
        "vram_tile_checks_s1": s1_55["vram_tile_checks"],
        "vram_tile_checks_s2": s2["vram_tile_checks"],
        "session1_cold_boot_status": s1_55["boot"]["boot_status"],
        "session1_save1_tick": s1_55["after_save1"]["tick"],
        "session1_save2_tick": s1_55["after_save2"]["tick"],
        "session2_resumed_tick": s2["boot"]["tick"],
        "session2_exact_resume_match": True,
        "session2_plus16_continuous_parity": True,
        "session3_fallback_status": s3["boot"]["boot_status"],
        "session3_fallback_seq": s3["boot"]["last_seq"],
        "session3_fallback_tick": s3["boot"]["tick"],
        "session3_exact_fallback_match": True,
        "t_cycles": {
            "e6_load_state_cold": s1_55["costs"]["e6_load_state"][0],
            "e6_load_state_warm": s2["costs"]["e6_load_state"][0],
            "e6_load_state_fallback": s3["costs"]["e6_load_state"][0],
            "e6_save_state_min_max": [
                min(s1_55["costs"]["e6_save_state"]),
                max(s1_55["costs"]["e6_save_state"]),
            ],
            "e2_step_max": max(s1_55["costs"]["e2_step"]),
            "e5_online_step_max": max(s1_55["costs"]["e5_online_step"]),
            "e2_render_max": max(s1_55["costs"]["e2_render"]),
        },
        "ticks_per_second_s1": s1_55["ticks_per_second"],
        "interval_t_cycles_min_max_s1": s1_55["interval_t_cycles_min_max"],
    }
    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(report, indent=2) + "\n", encoding="ascii")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
