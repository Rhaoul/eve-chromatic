"""Run and independently verify PASS 08 closed-loop relational campaign (Volet A, 896 runs)."""

import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path
import random
import struct
import subprocess


CELLS = 16
POOL_MAX = 64
LAGS = 8
PREFILL = 7
TOTAL = 512
PROBE_SILENT = 64
PROBE_POST = 64
EM_THRESH = 84
M_ON = 1536
M_OFF = 768
K_LOCK = 16
LAG_NONE = 0xFF
ERR_INIT = 16384
A1_BYTES = 112
A2_BYTES = 16
ARM_BYTES = 5 * A1_BYTES + 2 * A2_BYTES
SEEDS = tuple(range(801, 865))
ARMS = ("closed-loop", "open-loop")
SOURCES = ("reactive-d3", "replay-exact", "shifted", "periodic", "noise")
T_CRIT_63 = 1.9983405417721956  # Two-sided Student t_{0.975, df=63}


def xorshift32(rng):
    rng = (rng ^ ((rng << 13) & 0xFFFFFFFF)) & 0xFFFFFFFF
    rng = (rng ^ (rng >> 17)) & 0xFFFFFFFF
    rng = (rng ^ ((rng << 5) & 0xFFFFFFFF)) & 0xFFFFFFFF
    return rng


def clip8(v):
    return 0 if v < 0 else (255 if v > 255 else v)


def ewma128_u16(acc, val):
    return ((acc << 7) - acc + val + 64) >> 7


def py_e2_step(x, r, e, w, pool, u, regen):
    e_before, p_before = sum(e), sum(pool)
    nx, nr, ne, nw, npool = [0] * 16, [0] * 16, [0] * 16, [0] * 16, [0] * 16
    sum_up = sum_cb = sum_ca = sum_rg = 0
    for i in range(16):
        xl, xr = x[(i - 1) % 16], x[(i + 1) % 16]
        demand = 0 if x[i] == 0 else min(12, x[i] // 16 + 4)
        up = min(demand, pool[i], 255 - e[i])
        e_mid = e[i] + up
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
        nx[i], ne[i], nr[i], nw[i] = xn, e_avail - ca, clip8(r[i] - 8 + xn // 8), wn
        after = pool[i] - up
        add = min(regen, POOL_MAX - after)
        npool[i] = after + add
        sum_up += up
        sum_cb += cb
        sum_ca += ca
        sum_rg += add
    ok = (sum(ne) - e_before == sum_up - sum_cb - sum_ca) and (sum(npool) - p_before == sum_rg - sum_up)
    viable = (sum(nx) > 0) and (nx.count(255) < 16) and (sum(ne) > 0)
    return nx, nr, ne, nw, npool, ok, viable


def py_e5_init():
    return {
        "base": [128, 128],
        "tables": [[128] * 4 for _ in range(LAGS)],
        "err_ewma": [ERR_INIT] * (1 + LAGS),
        "em_hist": 0,
        "prev_y": 0,
        "best_lag": 0,
        "cand_lag": 0,
        "active_lag": LAG_NONE,
        "lock_streak": 0,
        "omega": 0,
    }


def py_e5_step(pred, em_bit, y_bit):
    y255 = 255 if y_bit else 0
    py = pred["prev_y"]
    hist = ((pred["em_hist"] << 1) | (em_bit & 1)) & 0xFF
    pred["em_hist"] = hist

    pred["err_ewma"][0] = ewma128_u16(pred["err_ewma"][0], (pred["base"][py] - y255) ** 2)
    pred["base"][py] = (7 * pred["base"][py] + y255 + 4) >> 3

    best_err = 0xFFFF
    best_i = 0
    for i in range(LAGS):
        k = (py << 1) | ((hist >> i) & 1)
        e = ewma128_u16(pred["err_ewma"][i + 1], (pred["tables"][i][k] - y255) ** 2)
        pred["err_ewma"][i + 1] = e
        pred["tables"][i][k] = (7 * pred["tables"][i][k] + y255 + 4) >> 3
        if e < best_err:
            best_err = e
            best_i = i
    pred["best_lag"] = best_i
    gap = pred["err_ewma"][0] - best_err if pred["err_ewma"][0] > best_err else 0

    if pred["active_lag"] == LAG_NONE:
        if gap >= M_ON:
            if pred["lock_streak"] > 0 and pred["cand_lag"] == best_i:
                pred["lock_streak"] += 1
            else:
                pred["cand_lag"] = best_i
                pred["lock_streak"] = 1
            if pred["lock_streak"] >= K_LOCK:
                pred["active_lag"] = best_i
                pred["lock_streak"] = 0
        else:
            pred["lock_streak"] = 0
    else:
        act_err = pred["err_ewma"][1 + pred["active_lag"]]
        if pred["err_ewma"][0] <= act_err or (pred["err_ewma"][0] - act_err) <= M_OFF:
            pred["active_lag"] = LAG_NONE
            pred["lock_streak"] = 0
        elif best_i != pred["active_lag"] and gap >= M_ON:
            if pred["lock_streak"] > 0 and pred["cand_lag"] == best_i:
                pred["lock_streak"] += 1
            else:
                pred["cand_lag"] = best_i
                pred["lock_streak"] = 1
            if pred["lock_streak"] >= K_LOCK:
                pred["active_lag"] = best_i
                pred["lock_streak"] = 0
        else:
            pred["lock_streak"] = 0

    if pred["active_lag"] == LAG_NONE:
        pred["omega"] = 0
    else:
        act_err = pred["err_ewma"][1 + pred["active_lag"]]
        gap_act = pred["err_ewma"][0] - act_err if pred["err_ewma"][0] > act_err else 0
        above = gap_act - M_OFF if gap_act > M_OFF else 0
        scaled = above >> 4
        pred["omega"] = 255 if scaled > 255 else scaled
    pred["prev_y"] = y_bit


def py_reactive(rng_src, next_hist, prev_y, lag):
    rng_src = xorshift32(rng_src)
    roll = (rng_src >> 24) & 255
    if roll < 128:
        y = (next_hist >> lag) & 1
    elif roll < 224:
        y = prev_y
    else:
        y = roll & 1
    return rng_src, y


def py_run_seed(seed):
    out = bytearray()
    for closed_loop in (1, 0):
        reactive_tape = [0] * TOTAL
        for src in SOURCES:
            if src == "replay-exact":
                rng_endo = ((seed * 0x85EBCA6B) & 0xFFFFFFFF) ^ 0x55667788
            else:
                rng_endo = ((seed * 0x9E3779B9) & 0xFFFFFFFF) ^ 0x11223344
            rng_src = ((seed * 0xC2B2AE35) & 0xFFFFFFFF) ^ 0x99AABBCC
            rng_endo = rng_endo or 1
            rng_src = rng_src or 1

            x, r, e, w, pool = [64] * 16, [0] * 16, [128] * 16, [32] * 16, [32] * 16
            pred = py_e5_init()
            cons_ok = 1
            viable = lock_ticks = em_256 = em_tot = sum_x8_256 = 0
            tape_pack = bytearray(64)

            for _ in range(PREFILL):
                rng_endo = xorshift32(rng_endo)
                u = [0] * 16
                if (rng_endo >> 24) & 1:
                    u[8] = 64
                x, r, e, w, pool, ok, _ = py_e2_step(x, r, e, w, pool, u, 6)
                if not ok:
                    cons_ok = 0
                em = 1 if x[8] >= EM_THRESH else 0
                pred["em_hist"] = ((pred["em_hist"] << 1) | em) & 0xFF

            for t in range(TOTAL):
                rng_endo = xorshift32(rng_endo)
                u = [0] * 16
                if (rng_endo >> 24) & 1:
                    u[8] = 64 + (pred["omega"] >> 2) if closed_loop else 64
                if pred["prev_y"]:
                    u[0] = 128
                x, r, e, w, pool, ok, viab = py_e2_step(x, r, e, w, pool, u, 6)
                if not ok:
                    cons_ok = 0
                if viab:
                    viable += 1
                em = 1 if x[8] >= EM_THRESH else 0
                em_tot += em
                if t >= 256:
                    em_256 += em
                    sum_x8_256 += x[8]
                next_hist = ((pred["em_hist"] << 1) | em) & 0xFF

                if src == "reactive-d3":
                    rng_src, y_bit = py_reactive(rng_src, next_hist, pred["prev_y"], 3)
                    reactive_tape[t] = y_bit
                elif src == "replay-exact":
                    y_bit = reactive_tape[t]
                elif src == "shifted":
                    y_bit = reactive_tape[(t + 17) & 511]
                elif src == "periodic":
                    y_bit = 1 if (t & 3) == 0 else 0
                else:
                    rng_src = xorshift32(rng_src)
                    y_bit = ((rng_src >> 24) & 255) & 1

                if y_bit:
                    tape_pack[t >> 3] |= 1 << (t & 7)
                py_e5_step(pred, em, y_bit)
                if t >= 128 and pred["active_lag"] != LAG_NONE:
                    lock_ticks += 1

            w_end = list(w)
            probe_x4 = [0] * 16
            for t in range(PROBE_SILENT + PROBE_POST):
                u = [0] * 16
                if t == PROBE_SILENT:
                    u[8] = 128
                x, r, e, w, pool, ok, viab = py_e2_step(x, r, e, w, pool, u, 6)
                if not ok:
                    cons_ok = 0
                if viab:
                    viable += 1
                if t == PROBE_SILENT + 4:
                    probe_x4 = list(x)

            out.extend(tape_pack)
            out.extend(w_end)
            out.extend(probe_x4)
            out.extend(struct.pack(
                "<BBBBHHHHI",
                pred["active_lag"], pred["best_lag"], pred["omega"], cons_ok,
                viable, lock_ticks, em_256, em_tot, sum_x8_256,
            ))

        # A2 switch-d3-d5
        rng_endo = (((seed * 0x9E3779B9) & 0xFFFFFFFF) ^ 0x11223344) or 1
        rng_src = (((seed * 0xC2B2AE35) & 0xFFFFFFFF) ^ 0x99AABBCC) or 1
        x, r, e, w, pool = [64] * 16, [0] * 16, [128] * 16, [32] * 16, [32] * 16
        pred = py_e5_init()
        cons_ok = 1
        viable = lag5_tail = sum_x8_tail = 0
        switch_lat = 0xFFFF
        lag_512, omega_512 = LAG_NONE, 0
        for _ in range(PREFILL):
            rng_endo = xorshift32(rng_endo)
            u = [0] * 16
            if (rng_endo >> 24) & 1:
                u[8] = 64
            x, r, e, w, pool, ok, _ = py_e2_step(x, r, e, w, pool, u, 6)
            if not ok:
                cons_ok = 0
            pred["em_hist"] = ((pred["em_hist"] << 1) | (1 if x[8] >= EM_THRESH else 0)) & 0xFF
        for t in range(1024):
            rng_endo = xorshift32(rng_endo)
            u = [0] * 16
            if (rng_endo >> 24) & 1:
                u[8] = 64 + (pred["omega"] >> 2) if closed_loop else 64
            if pred["prev_y"]:
                u[0] = 128
            x, r, e, w, pool, ok, viab = py_e2_step(x, r, e, w, pool, u, 6)
            if not ok:
                cons_ok = 0
            if viab:
                viable += 1
            em = 1 if x[8] >= EM_THRESH else 0
            next_hist = ((pred["em_hist"] << 1) | em) & 0xFF
            rng_src, y_bit = py_reactive(rng_src, next_hist, pred["prev_y"], 3 if t < 512 else 5)
            py_e5_step(pred, em, y_bit)
            if t == 511:
                lag_512, omega_512 = pred["active_lag"], pred["omega"]
            if t >= 512 and switch_lat == 0xFFFF and pred["active_lag"] == 5:
                switch_lat = t - 512
            if t >= 768:
                if pred["active_lag"] == 5:
                    lag5_tail += 1
                sum_x8_tail += x[8]
        out.extend(struct.pack(
            "<BBBBBBHHHI",
            lag_512, pred["active_lag"], omega_512, pred["omega"], cons_ok, 0,
            viable, switch_lat, lag5_tail, sum_x8_tail,
        ))

        # A2 decouple-reconnect
        rng_endo = (((seed * 0x9E3779B9) & 0xFFFFFFFF) ^ 0x11223344) or 1
        rng_src = (((seed * 0xC2B2AE35) & 0xFFFFFFFF) ^ 0x99AABBCC) or 1
        x, r, e, w, pool = [64] * 16, [0] * 16, [128] * 16, [32] * 16, [32] * 16
        pred = py_e5_init()
        cons_ok = 1
        viable = sum_x8_tail = 0
        unlock_lat = relock_lat = 0xFFFF
        lag_512 = lag_1024 = LAG_NONE
        omega_1024 = 0
        for _ in range(PREFILL):
            rng_endo = xorshift32(rng_endo)
            u = [0] * 16
            if (rng_endo >> 24) & 1:
                u[8] = 64
            x, r, e, w, pool, ok, _ = py_e2_step(x, r, e, w, pool, u, 6)
            if not ok:
                cons_ok = 0
            pred["em_hist"] = ((pred["em_hist"] << 1) | (1 if x[8] >= EM_THRESH else 0)) & 0xFF
        for t in range(1536):
            rng_endo = xorshift32(rng_endo)
            u = [0] * 16
            if (rng_endo >> 24) & 1:
                u[8] = 64 + (pred["omega"] >> 2) if closed_loop else 64
            if pred["prev_y"]:
                u[0] = 128
            x, r, e, w, pool, ok, viab = py_e2_step(x, r, e, w, pool, u, 6)
            if not ok:
                cons_ok = 0
            if viab:
                viable += 1
            em = 1 if x[8] >= EM_THRESH else 0
            next_hist = ((pred["em_hist"] << 1) | em) & 0xFF
            if t < 512 or t >= 1024:
                rng_src, y_bit = py_reactive(rng_src, next_hist, pred["prev_y"], 3)
            else:
                rng_src = xorshift32(rng_src)
                y_bit = ((rng_src >> 24) & 255) & 1
            py_e5_step(pred, em, y_bit)
            if t == 511:
                lag_512 = pred["active_lag"]
            if t == 1023:
                lag_1024, omega_1024 = pred["active_lag"], pred["omega"]
            if 512 <= t < 1024 and unlock_lat == 0xFFFF and pred["active_lag"] == LAG_NONE:
                unlock_lat = t - 512
            if t >= 1024 and relock_lat == 0xFFFF and pred["active_lag"] == 3:
                relock_lat = t - 1024
            if t >= 1280:
                sum_x8_tail += x[8]
        out.extend(struct.pack(
            "<BBBBBBHHHI",
            lag_512, lag_1024, pred["active_lag"], omega_1024, pred["omega"], cons_ok,
            viable, unlock_lat, relock_lat, sum_x8_tail,
        ))
    return bytes(out)


def stats_ci95(values):
    n = len(values)
    mean = sum(values) / n
    var = sum((v - mean) ** 2 for v in values) / (n - 1)
    sd = math.sqrt(var)
    half = T_CRIT_63 * sd / math.sqrt(n)
    return {
        "mean": round(mean, 6),
        "sd": round(sd, 6),
        "ci95_low": round(mean - half, 6),
        "ci95_high": round(mean + half, 6),
    }


def perm_p_sign(values, n_perm=1000, seed=202608):
    rng = random.Random(seed)
    obs = abs(sum(values) / len(values))
    ge = 0
    for _ in range(n_perm):
        s = sum(v if rng.getrandbits(1) else -v for v in values) / len(values)
        if abs(s) >= obs:
            ge += 1
    return round((ge + 1) / (n_perm + 1), 6)


def run_campaign(runner, output):
    rows_a1 = []
    rows_a2 = []
    all_raw = bytearray()
    a1_data = {arm: {s: [] for s in SOURCES} for arm in ARMS}
    a1_pairs = {arm: {"dx8": [], "dem": [], "dw": [], "dprobe": []} for arm in ARMS}
    a2_switch = {arm: [] for arm in ARMS}
    a2_decouple = {arm: [] for arm in ARMS}

    for seed in SEEDS:
        data = subprocess.run([str(runner), str(seed)], check=True, stdout=subprocess.PIPE).stdout
        expected = py_run_seed(seed)
        if data != expected:
            raise ValueError(f"Python/C mismatch at seed={seed}")
        all_raw.extend(data)

        for arm_idx, arm in enumerate(ARMS):
            base_off = arm_idx * ARM_BYTES
            tapes = {}
            ws = {}
            probes = {}
            x8s = {}
            ems = {}
            for s_idx, src in enumerate(SOURCES):
                rec = data[base_off + s_idx * A1_BYTES: base_off + (s_idx + 1) * A1_BYTES]
                tape = rec[:64]
                w = list(rec[64:80])
                px4 = list(rec[80:96])
                act, best, omega, cons, viab, lock_t, em256, emtot, sx8 = struct.unpack("<BBBBHHHHI", rec[96:112])
                if not cons or viab != TOTAL + PROBE_SILENT + PROBE_POST:
                    raise ValueError(f"Integrity failed at seed={seed} {arm} {src}: cons={cons} viab={viab}")
                mx8 = sx8 / 256.0
                em_rate = em256 / 256.0
                lock_rate = lock_t / 384.0
                tapes[src], ws[src], probes[src], x8s[src], ems[src] = tape, w, px4, mx8, em_rate
                a1_data[arm][src].append((act, best, omega, lock_rate, mx8, em_rate))
                rows_a1.append(dict(
                    seed=seed, arm=arm, source=src, active_lag=act, best_lag=best, omega=omega,
                    lock_ticks_128_512=lock_t, lock_rate=round(lock_rate, 6),
                    mean_x8_256_512=round(mx8, 6), em_rate_256_512=round(em_rate, 6),
                    em_ones_total=emtot, viable_ticks=viab, conservation_ok=cons,
                    tape_sha256=hashlib.sha256(tape).hexdigest(),
                ))
            if tapes["reactive-d3"] != tapes["replay-exact"]:
                raise ValueError(f"Tape mismatch at seed={seed} {arm}")
            a1_pairs[arm]["dx8"].append(x8s["reactive-d3"] - x8s["replay-exact"])
            a1_pairs[arm]["dem"].append(ems["reactive-d3"] - ems["replay-exact"])
            a1_pairs[arm]["dw"].append(sum(abs(a - b) for a, b in zip(ws["reactive-d3"], ws["replay-exact"])))
            a1_pairs[arm]["dprobe"].append(sum(abs(a - b) for a, b in zip(probes["reactive-d3"], probes["replay-exact"])))

            sw_off = base_off + 5 * A1_BYTES
            l512, l1024, o512, o1024, cons, _, viab, sw_lat, l5_tail, sx8_t = struct.unpack(
                "<BBBBBBHHHI", data[sw_off: sw_off + A2_BYTES]
            )
            if not cons or viab != 1024:
                raise ValueError(f"A2 switch integrity failed at seed={seed} {arm}")
            a2_switch[arm].append((l512, l1024, sw_lat, l5_tail, sx8_t / 256.0))
            rows_a2.append(dict(
                seed=seed, arm=arm, scenario="switch-d3-d5",
                lag_512=l512, lag_1024=l1024, lag_1536="",
                lat_1=sw_lat, lat_2="", tail_hits=l5_tail,
                mean_x8_tail=round(sx8_t / 256.0, 6), viable_ticks=viab, conservation_ok=cons,
            ))

            dc_off = sw_off + A2_BYTES
            l512, l1024, l1536, o1024, o1536, cons, viab, ul_lat, rl_lat, sx8_t = struct.unpack(
                "<BBBBBBHHHI", data[dc_off: dc_off + A2_BYTES]
            )
            if not cons or viab != 1536:
                raise ValueError(f"A2 decouple integrity failed at seed={seed} {arm}")
            a2_decouple[arm].append((l512, l1024, l1536, ul_lat, rl_lat, sx8_t / 256.0))
            rows_a2.append(dict(
                seed=seed, arm=arm, scenario="decouple-reconnect",
                lag_512=l512, lag_1024=l1024, lag_1536=l1536,
                lat_1=ul_lat, lat_2=rl_lat, tail_hits="",
                mean_x8_tail=round(sx8_t / 256.0, 6), viable_ticks=viab, conservation_ok=cons,
            ))

    summary = {"a1": {}, "a2": {}, "contrasts_closed_minus_open": {}}
    for arm in ARMS:
        summary["a1"][arm] = {}
        for src in SOURCES:
            items = a1_data[arm][src]
            acts = Counter(x[0] for x in items)
            summary["a1"][arm][src] = {
                "active_lag_counts": {str(k): acts[k] for k in sorted(acts)},
                "lag3_hits": acts[3],
                "abstention_hits": acts[LAG_NONE],
                "false_lock_rate_128_512": stats_ci95([x[3] for x in items]),
                "mean_x8_256_512": stats_ci95([x[4] for x in items]),
                "em_rate_256_512": stats_ci95([x[5] for x in items]),
                "omega_end_mean": round(sum(x[2] for x in items) / len(items), 2),
            }
        summary["a1"][arm]["pairs_reactive_minus_replay"] = {
            k: stats_ci95(v) for k, v in a1_pairs[arm].items()
        }

        sw = a2_switch[arm]
        sw_lats = [x[2] for x in sw if x[2] != 0xFFFF]
        dc = a2_decouple[arm]
        ul_lats = [x[3] for x in dc if x[3] != 0xFFFF]
        rl_lats = [x[4] for x in dc if x[4] != 0xFFFF]
        summary["a2"][arm] = {
            "switch_d3_d5": {
                "lag3_at_512": sum(1 for x in sw if x[0] == 3),
                "lag5_at_1024": sum(1 for x in sw if x[1] == 5),
                "switch_latency_mean": round(sum(sw_lats) / len(sw_lats), 2) if sw_lats else None,
                "switch_latency_max": max(sw_lats) if sw_lats else None,
                "lag5_tail_rate": round(sum(x[3] for x in sw) / (len(sw) * 256.0), 6),
            },
            "decouple_reconnect": {
                "lag3_at_512": sum(1 for x in dc if x[0] == 3),
                "abstain_at_1024": sum(1 for x in dc if x[1] == LAG_NONE),
                "lag3_at_1536": sum(1 for x in dc if x[2] == 3),
                "unlock_latency_mean": round(sum(ul_lats) / len(ul_lats), 2) if ul_lats else None,
                "relock_latency_mean": round(sum(rl_lats) / len(rl_lats), 2) if rl_lats else None,
            },
        }

    for k in ("dx8", "dem", "dw", "dprobe"):
        diff = [a - b for a, b in zip(a1_pairs["closed-loop"][k], a1_pairs["open-loop"][k])]
        st = stats_ci95(diff)
        st["p_perm"] = perm_p_sign(diff)
        summary["contrasts_closed_minus_open"][k] = st

    cl_a1 = summary["a1"]["closed-loop"]
    cl_a2 = summary["a2"]["closed-loop"]
    summary["criteria"] = {
        "a1_lag3_ge_56": cl_a1["reactive-d3"]["lag3_hits"] >= 56,
        "a1_false_lock_controls_le_5pct": all(
            cl_a1[s]["false_lock_rate_128_512"]["mean"] <= 0.05
            for s in ("replay-exact", "shifted", "periodic", "noise")
        ),
        "a2_switch_lag5_ge_56": cl_a2["switch_d3_d5"]["lag5_at_1024"] >= 56,
        "a2_decouple_abstain_ge_56": cl_a2["decouple_reconnect"]["abstain_at_1024"] >= 56,
        "a2_reconnect_lag3_ge_56": cl_a2["decouple_reconnect"]["lag3_at_1536"] >= 56,
        "c_x8_ci95_low_gt_0": summary["contrasts_closed_minus_open"]["dx8"]["ci95_low"] > 0.0,
        "c_x8_p_perm_lt_001": summary["contrasts_closed_minus_open"]["dx8"]["p_perm"] < 0.01,
    }
    summary["raw_sha256"] = hashlib.sha256(all_raw).hexdigest()
    summary["raw_bytes"] = len(all_raw)
    summary["total_runs"] = len(rows_a1) + len(rows_a2)

    output.mkdir(parents=True, exist_ok=True)
    with (output / "a1_summary.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows_a1[0].keys()))
        w.writeheader()
        w.writerows(rows_a1)
    with (output / "a2_summary.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows_a2[0].keys()))
        w.writeheader()
        w.writerows(rows_a2)
    (output / "analysis.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--runner", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    summary = run_campaign(args.runner, args.out)
    print(json.dumps(summary["criteria"], indent=2))
    print("C_x8:", summary["contrasts_closed_minus_open"]["dx8"])
    print("raw_bytes:", summary["raw_bytes"], "sha256:", summary["raw_sha256"])


if __name__ == "__main__":
    main()
