"""Run and independently verify PASS 06 / E5 Symbiosis Volet A (320 runs)."""

import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path
import struct
import subprocess


CELLS = 16
POOL_MAX = 64
LAGS = 8
PREFILL = 7
TRAIN = 256
TOTAL = 512
EM_THRESH = 84
REC_BYTES = 96
SEEDS = tuple(range(701, 765))
SOURCES = ("reactive-d3", "replay-exact", "shifted", "periodic", "noise")
DENOM = 256.0 * 255.0 * 255.0
T_CRIT_63 = 1.9983405417721956  # Two-sided Student t_{0.975, df=63}


def xorshift32(rng):
    rng = (rng ^ ((rng << 13) & 0xFFFFFFFF)) & 0xFFFFFFFF
    rng = (rng ^ (rng >> 17)) & 0xFFFFFFFF
    rng = (rng ^ ((rng << 5) & 0xFFFFFFFF)) & 0xFFFFFFFF
    return rng


def clip8(v):
    return 0 if v < 0 else (255 if v > 255 else v)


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


def py_run_seed(seed):
    out = bytearray()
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
        base = [128, 128]
        tables = [[128] * 4 for _ in range(LAGS)]
        errors = [0] * (1 + LAGS)
        em_hist = 0
        prev_y = 0
        best_lag = 0
        cons_ok = 1
        viable_ticks = 0
        eval_base = eval_lag = em_ones = 0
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
            em_hist = ((em_hist << 1) | em) & 0xFF

        for t in range(TOTAL):
            rng_endo = xorshift32(rng_endo)
            u = [0] * 16
            if (rng_endo >> 24) & 1:
                u[8] = 64
            if prev_y:
                u[0] = 128
            x, r, e, w, pool, ok, viab = py_e2_step(x, r, e, w, pool, u, 6)
            if not ok:
                cons_ok = 0
            if viab:
                viable_ticks += 1
            em = 1 if x[8] >= EM_THRESH else 0
            em_ones += em
            em_hist = ((em_hist << 1) | em) & 0xFF

            if src == "reactive-d3":
                rng_src = xorshift32(rng_src)
                roll = (rng_src >> 24) & 255
                if roll < 128:
                    y_bit = (em_hist >> 3) & 1
                elif roll < 224:
                    y_bit = prev_y
                else:
                    y_bit = roll & 1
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
            y255 = 255 if y_bit else 0

            if t < TRAIN:
                errors[0] += (base[prev_y] - y255) ** 2
                base[prev_y] = (7 * base[prev_y] + y255 + 4) >> 3
                for lag in range(LAGS):
                    k = 2 * prev_y + ((em_hist >> lag) & 1)
                    errors[lag + 1] += (tables[lag][k] - y255) ** 2
                    tables[lag][k] = (7 * tables[lag][k] + y255 + 4) >> 3
                if t == TRAIN - 1:
                    best_lag = min(range(LAGS), key=lambda lag: errors[lag + 1])
            else:
                k = 2 * prev_y + ((em_hist >> best_lag) & 1)
                eval_base += (base[prev_y] - y255) ** 2
                eval_lag += (tables[best_lag][k] - y255) ** 2
            prev_y = y_bit

        out.extend(tape_pack)
        out.extend(w)
        out.extend(struct.pack("<BBHIII", best_lag, cons_ok, viable_ticks, eval_base, eval_lag, em_ones))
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


def run_campaign(runner, output):
    rows = []
    by_src = {s: [] for s in SOURCES}
    contrasts = []
    dw_reactive_replay = []
    all_raw = bytearray()

    for seed in SEEDS:
        data = subprocess.run([str(runner), str(seed)], check=True, stdout=subprocess.PIPE).stdout
        expected = py_run_seed(seed)
        if data != expected:
            raise ValueError(f"Python/C mismatch at seed={seed}")
        all_raw.extend(data)

        tapes = {}
        ws = {}
        gains = {}
        for idx, src in enumerate(SOURCES):
            rec = data[idx * REC_BYTES:(idx + 1) * REC_BYTES]
            tape = rec[:64]
            w = list(rec[64:80])
            best_lag, cons_ok, viable, e_base, e_lag, em_ones = struct.unpack("<BBHIII", rec[80:96])
            if not cons_ok:
                raise ValueError(f"Conservation failed at seed={seed} {src}")
            if viable != TOTAL:
                raise ValueError(f"Viability dropped ({viable}/{TOTAL}) at seed={seed} {src}")
            gain = (e_base - e_lag) / DENOM
            tapes[src] = tape
            ws[src] = w
            gains[src] = gain
            by_src[src].append((gain, best_lag, em_ones, e_base, e_lag))
            rows.append(dict(
                seed=seed, source=src, best_lag=best_lag, conservation_ok=cons_ok,
                viable_ticks=viable, eval_base=e_base, eval_lag=e_lag,
                brier_gain=round(gain, 6), em_ones=em_ones,
                tape_sha256=hashlib.sha256(tape).hexdigest(),
                w_profile=" ".join(str(v) for v in w),
            ))
        if tapes["reactive-d3"] != tapes["replay-exact"]:
            raise ValueError(f"Unmatched tape between reactive-d3 and replay-exact at seed={seed}")
        contrasts.append(gains["reactive-d3"] - gains["replay-exact"])
        dw_reactive_replay.append(sum(abs(a - b) for a, b in zip(ws["reactive-d3"], ws["replay-exact"])))

    summary = {"sources": {}}
    for src in SOURCES:
        gs = [x[0] for x in by_src[src]]
        lags = Counter(x[1] for x in by_src[src])
        ems = [x[2] for x in by_src[src]]
        summary["sources"][src] = {
            "gain": stats_ci95(gs),
            "lag_counts": {str(k): lags[k] for k in sorted(lags)},
            "lag3_hits": lags[3],
            "em_ones_min_max": [min(ems), max(ems)],
        }
    summary["contrast_reactive_minus_replay"] = stats_ci95(contrasts)
    summary["dw_reactive_vs_replay"] = {
        "min": min(dw_reactive_replay),
        "max": max(dw_reactive_replay),
        "mean": round(sum(dw_reactive_replay) / len(dw_reactive_replay), 2),
    }
    summary["raw_sha256"] = hashlib.sha256(all_raw).hexdigest()
    summary["raw_bytes"] = len(all_raw)

    r_mean = summary["sources"]["reactive-d3"]["gain"]["mean"]
    j_mean = summary["sources"]["replay-exact"]["gain"]["mean"]
    c_low = summary["contrast_reactive_minus_replay"]["ci95_low"]
    lag3 = summary["sources"]["reactive-d3"]["lag3_hits"]
    summary["criteria"] = {
        "reactive_gain_ge_0_03": r_mean >= 0.03,
        "abs_replay_gain_le_0_01": abs(j_mean) <= 0.01,
        "contrast_ci95_low_gt_0": c_low > 0.0,
        "reactive_lag3_ge_56_of_64": lag3 >= 56,
    }

    output.mkdir(parents=True, exist_ok=True)
    with (output / "summary.csv").open("w", newline="", encoding="ascii") as h:
        w = csv.DictWriter(h, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (output / "analysis.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="ascii")
    print(f"{len(rows)} runs verified. Python parity OK. Conservation OK (320/320). Viability OK (512/512).")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    run_campaign(args.runner.resolve(), args.out)
