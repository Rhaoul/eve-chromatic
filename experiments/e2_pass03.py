"""Run and independently verify the E2 PASS 03 mycelium plasticity campaign."""

import argparse
import csv
import gzip
import hashlib
import io
from pathlib import Path
import subprocess


CELLS = 16
POOL_MAX = 64
PHASE1_TICKS = 512
PHASE2_TICKS = 256
REC_BYTES = 4 * CELLS
TRAJ_BYTES = 2 * CELLS + PHASE2_TICKS * REC_BYTES

CONDITIONS = ("plastic", "fixed", "shuffled")
PROBES = ("probe-pulse0", "probe-wave-cw", "probe-wave-ccw")


def histories():
    for h in ("steady", "wave-cw", "wave-ccw", "source-0", "source-0-8"):
        yield h, 1
    for seed in range(401, 409):
        yield "iso-random", seed


def xorshift32(rng):
    rng = (rng ^ ((rng << 13) & 0xFFFFFFFF)) & 0xFFFFFFFF
    rng = (rng ^ (rng >> 17)) & 0xFFFFFFFF
    rng = (rng ^ ((rng << 5) & 0xFFFFFFFF)) & 0xFFFFFFFF
    return rng


def clip8(v):
    return 0 if v < 0 else (255 if v > 255 else v)


def py_step(x, r, e, w, pool, u, regen, plastic_on):
    e_before, p_before = sum(e), sum(pool)
    nx, nr, ne, nw = [0] * 16, [0] * 16, [0] * 16, [0] * 16
    npool = [0] * 16
    sum_up = sum_cb = sum_ca = sum_rg = 0

    for i in range(16):
        xl = x[(i - 1) % 16]
        xr = x[(i + 1) % 16]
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
        if plastic_on and e_avail >= 32 and xn > x[i]:
            if xl >= xr + 8 and wn < 56:
                wn += 1
            elif xr >= xl + 8 and wn > 8:
                wn -= 1

        nx[i] = xn
        ne[i] = e_avail - ca
        nr[i] = clip8(r[i] - 8 + xn // 8)
        nw[i] = wn
        after = pool[i] - up
        add = min(regen, POOL_MAX - after)
        npool[i] = after + add
        sum_up += up
        sum_cb += cb
        sum_ca += ca
        sum_rg += add

    ok = (sum(ne) - e_before == sum_up - sum_cb - sum_ca) and (sum(npool) - p_before == sum_rg - sum_up)
    return nx, nr, ne, nw, npool, ok


def py_simulate(hist, seed, cond, probe):
    rng = seed & 0xFFFFFFFF
    x, r, e, w, pool = [64] * 16, [0] * 16, [128] * 16, [32] * 16, [32] * 16
    cons_ok = True

    for t in range(1, PHASE1_TICKS + 1):
        u = [0] * 16
        if hist == "wave-cw" and (t & 1) == 1:
            u[((t - 1) // 2) & 15] = 128
        elif hist == "wave-ccw" and (t & 1) == 1:
            u[(16 - (((t - 1) // 2) & 15)) & 15] = 128
        elif hist == "source-0" and ((t - 1) & 15) == 0:
            u[0] = 128
        elif hist == "source-0-8":
            if ((t - 1) & 15) == 0:
                u[0] = 128
            elif ((t - 1) & 15) == 8:
                u[8] = 128
        elif hist == "iso-random" and ((t - 1) & 3) == 0:
            rng = xorshift32(rng)
            u[rng & 15] = 128
        x, r, e, w, pool, ok = py_step(x, r, e, w, pool, u, 6, cond != "fixed")
        cons_ok = cons_ok and ok

    w_raw = list(w)
    if cond == "fixed":
        w_p2 = [32] * 16
    elif cond == "shuffled":
        w_p2 = [w_raw[(i * 5 + 3) & 15] for i in range(16)]
    else:
        w_p2 = list(w_raw)

    out = bytearray(w_raw) + bytearray(w_p2)
    x, r, e, w, pool = [64] * 16, [0] * 16, [128] * 16, list(w_p2), [32] * 16

    for t in range(1, PHASE2_TICKS + 1):
        u = [0] * 16
        if probe == "probe-pulse0" and t == 1:
            u[0] = 128
        elif probe == "probe-wave-cw" and t <= 64 and (t & 1) == 1:
            u[((t - 1) // 2) & 15] = 96
        elif probe == "probe-wave-ccw" and t <= 64 and (t & 1) == 1:
            u[(16 - (((t - 1) // 2) & 15)) & 15] = 96
        x, r, e, w, pool, ok = py_step(x, r, e, w, pool, u, 6, False)
        cons_ok = cons_ok and ok
        out.extend(u)
        for i in range(16):
            out.extend((x[i], r[i], e[i]))

    return bytes(out), cons_ok


def measure(data, probe):
    if len(data) != TRAJ_BYTES:
        raise ValueError(f"Expected {TRAJ_BYTES} bytes, got {len(data)}")
    w_p2 = list(data[CELLS:2 * CELLS])
    diffs = [val - 32 for val in w_p2]
    mean_bias = round(sum(diffs) / CELLS, 3)
    radial_bias = round((sum(diffs[1:8]) - sum(diffs[9:16])) / 14.0, 3)
    mean_abs_dev = round(sum(abs(d) for d in diffs) / CELLS, 3)

    s_cw = s_ccw = resp_wave = 0
    min_e = 255
    for t in range(1, PHASE2_TICKS + 1):
        pos = 2 * CELLS + (t - 1) * REC_BYTES
        cells = data[pos + CELLS:pos + REC_BYTES]
        x = cells[0::3]
        e = cells[2::3]
        min_e = min(min_e, min(e))
        if probe == "probe-pulse0" and t <= 32:
            s_cw += sum(x[1:8])
            s_ccw += sum(x[9:16])
        if probe in ("probe-wave-cw", "probe-wave-ccw") and t <= 64:
            resp_wave += sum(x)

    return dict(
        mean_bias=mean_bias,
        radial_bias=radial_bias,
        mean_abs_dev=mean_abs_dev,
        w_profile=" ".join(str(v) for v in w_p2),
        s_cw=s_cw if probe == "probe-pulse0" else None,
        s_ccw=s_ccw if probe == "probe-pulse0" else None,
        pulse_asym=(s_cw - s_ccw) if probe == "probe-pulse0" else None,
        pulse_out=(s_cw + s_ccw) if probe == "probe-pulse0" else None,
        wave_resp=resp_wave if probe != "probe-pulse0" else None,
        min_energy_p2=min_e,
        trace_sha256=hashlib.sha256(data).hexdigest(),
    )


def run_campaign(runner, output):
    rows = []
    archive = io.BytesIO()
    with gzip.GzipFile(fileobj=archive, mode="wb", mtime=0) as compressed:
        for hist, seed in histories():
            for cond in CONDITIONS:
                for probe in PROBES:
                    cmd = [str(runner), hist, str(seed), cond, probe]
                    data = subprocess.run(cmd, check=True, stdout=subprocess.PIPE).stdout
                    expected, cons_ok = py_simulate(hist, seed, cond, probe)
                    if not cons_ok:
                        raise ValueError(f"Conservation failed at {hist} {seed} {cond} {probe}")
                    if data != expected:
                        raise ValueError(f"Python/C mismatch at {hist} {seed} {cond} {probe}")
                    metrics = measure(data, probe)
                    compressed.write(data)
                    rows.append(dict(history=hist, seed=seed, condition=cond,
                                     probe=probe, conservation_ok=1, **metrics))

    output.mkdir(parents=True, exist_ok=True)
    with (output / "summary.csv").open("w", newline="", encoding="ascii") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (output / "traces.bin.gz").write_bytes(archive.getvalue())
    uncompressed = gzip.open(output / "traces.bin.gz", "rb").read()
    sha = hashlib.sha256(uncompressed).hexdigest()
    print(f"{len(rows)} runs verified. Python parity OK. Conservation OK ({len(rows)}/{len(rows)}).")
    print(f"Uncompressed bytes: {len(uncompressed)} | SHA-256: {sha}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    run_campaign(args.runner.resolve(), args.out)
