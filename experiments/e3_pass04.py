"""Run and independently verify the E3 PASS 04 memory retention campaign."""

import argparse
import csv
import gzip
import hashlib
import io
from pathlib import Path
import subprocess


CELLS = 16
POOL_MAX = 64
P1_END = 512
P2_END = 768
P3_END = 896
P3_TICKS = P3_END - P2_END
REC_BYTES = 4 * CELLS
TRAJ_BYTES = 2 * CELLS + P3_TICKS * REC_BYTES

HISTORIES = ("steady", "wave-cw", "wave-ccw", "source-0", "source-4")
ARMS = ("memory", "reset", "frozen")
PROBES = ("final-pulse0", "final-pulse4")
PAIRS = (
    ("cw-vs-ccw", "wave-cw", "wave-ccw"),
    ("src0-vs-src4", "source-0", "source-4"),
    ("src0-vs-steady", "source-0", "steady"),
)


def latencies():
    yield "lat-silence", 1
    yield "lat-famine", 1
    for seed in range(501, 509):
        yield "lat-noise", seed


def xorshift32(rng):
    rng = (rng ^ ((rng << 13) & 0xFFFFFFFF)) & 0xFFFFFFFF
    rng = (rng ^ (rng >> 17)) & 0xFFFFFFFF
    rng = (rng ^ ((rng << 5) & 0xFFFFFFFF)) & 0xFFFFFFFF
    return rng


def clip8(v):
    return 0 if v < 0 else (255 if v > 255 else v)


def py_step(x, r, e, w, pool, u, regen, plastic_on):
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
        if plastic_on and e_avail >= 32 and xn > x[i]:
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
    return nx, nr, ne, nw, npool, ok


def py_simulate(hist, lat, seed, arm, probe):
    rng = seed & 0xFFFFFFFF
    x, r, e, w, pool = [64] * 16, [0] * 16, [128] * 16, [32] * 16, [32] * 16
    cons_ok = True

    for t in range(1, P1_END + 1):
        u = [0] * 16
        if hist == "wave-cw" and (t & 1) == 1:
            u[((t - 1) // 2) & 15] = 128
        elif hist == "wave-ccw" and (t & 1) == 1:
            u[(16 - (((t - 1) // 2) & 15)) & 15] = 128
        elif hist == "source-0" and ((t - 1) & 15) == 0:
            u[0] = 128
        elif hist == "source-4" and ((t - 1) & 15) == 0:
            u[4] = 128
        x, r, e, w, pool, ok = py_step(x, r, e, w, pool, u, 6, arm != "frozen")
        cons_ok = cons_ok and ok

    w_512 = list(w)
    if arm == "reset":
        x, r, e, w, pool = [64] * 16, [0] * 16, [128] * 16, [32] * 16, [32] * 16

    for t in range(P1_END + 1, P2_END + 1):
        u = [0] * 16
        regen = 0 if (lat == "lat-famine" and t <= 544) else 6
        if lat == "lat-noise" and ((t - 513) & 7) == 0:
            rng = xorshift32(rng)
            u[rng & 15] = 128
        x, r, e, w, pool, ok = py_step(x, r, e, w, pool, u, regen, arm != "frozen")
        cons_ok = cons_ok and ok

    w_768 = list(w)
    out = bytearray(w_512) + bytearray(w_768)

    for t in range(P2_END + 1, P3_END + 1):
        u = [0] * 16
        if t == 769:
            u[0 if probe == "final-pulse0" else 4] = 128
        x, r, e, w, pool, ok = py_step(x, r, e, w, pool, u, 6, False)
        cons_ok = cons_ok and ok
        out.extend(u)
        for i in range(16):
            out.extend((x[i], r[i], e[i]))

    return bytes(out), cons_ok


def extract_p3_signals(data):
    sigs = []
    for t in range(32):
        pos = 2 * CELLS + t * REC_BYTES
        cells = data[pos + CELLS:pos + REC_BYTES]
        sigs.append(cells[0::3])
    return sigs


def run_campaign(runner, output):
    raw_store = {}
    run_rows = []
    archive = io.BytesIO()

    with gzip.GzipFile(fileobj=archive, mode="wb", mtime=0) as compressed:
        for hist in HISTORIES:
            for lat, seed in latencies():
                for arm in ARMS:
                    for probe in PROBES:
                        cmd = [str(runner), hist, lat, str(seed), arm, probe]
                        data = subprocess.run(cmd, check=True, stdout=subprocess.PIPE).stdout
                        expected, cons_ok = py_simulate(hist, lat, seed, arm, probe)
                        if not cons_ok:
                            raise ValueError(f"Conservation failed at {hist} {lat} {seed} {arm} {probe}")
                        if data != expected:
                            raise ValueError(f"Python/C mismatch at {hist} {lat} {seed} {arm} {probe}")
                        w512 = list(data[:CELLS])
                        w768 = list(data[CELLS:2 * CELLS])
                        sigs = extract_p3_signals(data)
                        a0 = sum(sum(s[1:8]) - sum(s[9:16]) for s in sigs)
                        s0 = sum(sum(s[1:4]) + sum(s[13:16]) for s in sigs)
                        s4 = sum(sum(s[1:4]) + sum(s[5:8]) for s in sigs)
                        raw_store[(hist, lat, seed, arm, probe)] = (w512, w768, sigs, a0, s0, s4)
                        compressed.write(data)
                        run_rows.append(dict(
                            history=hist, latency=lat, seed=seed, arm=arm, probe=probe,
                            conservation_ok=1, asym_0=a0, arc_0=s0, arc_4=s4,
                            trace_sha256=hashlib.sha256(data).hexdigest(),
                        ))

    pair_rows = []
    for pair_name, ha, hb in PAIRS:
        for lat, seed in latencies():
            for arm in ARMS:
                for probe in PROBES:
                    wa512, wa768, sa, a0_a, s0_a, s4_a = raw_store[(ha, lat, seed, arm, probe)]
                    wb512, wb768, sb, a0_b, s0_b, s4_b = raw_store[(hb, lat, seed, arm, probe)]
                    d_l1 = sum(abs(x - y) for ta, tb in zip(sa, sb) for x, y in zip(ta, tb))
                    d_w512 = sum(abs(x - y) for x, y in zip(wa512, wb512))
                    d_w768 = sum(abs(x - y) for x, y in zip(wa768, wb768))
                    if arm == "reset" and d_l1 != 0:
                        raise ValueError(f"Reset control leaked: {pair_name} {lat} {seed} {probe} D_L1={d_l1}")
                    pair_rows.append(dict(
                        pair=pair_name, latency=lat, seed=seed, arm=arm, probe=probe,
                        d_l1=d_l1, d_w512=d_w512, d_w768=d_w768,
                        asym_a=a0_a, asym_b=a0_b, delta_asym=a0_a - a0_b,
                        arc0_diff=s0_a - s0_b, arc4_diff=s4_a - s4_b,
                    ))

    output.mkdir(parents=True, exist_ok=True)
    with (output / "summary.csv").open("w", newline="", encoding="ascii") as h:
        w = csv.DictWriter(h, fieldnames=run_rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(run_rows)
    with (output / "pairs.csv").open("w", newline="", encoding="ascii") as h:
        w = csv.DictWriter(h, fieldnames=pair_rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(pair_rows)
    (output / "traces.bin.gz").write_bytes(archive.getvalue())
    uncompressed = gzip.open(output / "traces.bin.gz", "rb").read()
    sha = hashlib.sha256(uncompressed).hexdigest()
    print(f"{len(run_rows)} runs verified ({len(pair_rows)} pair comparisons). "
          f"Python parity OK. Conservation OK ({len(run_rows)}/{len(run_rows)}). Reset control OK (D_L1==0).")
    print(f"Uncompressed bytes: {len(uncompressed)} | SHA-256: {sha}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    run_campaign(args.runner.resolve(), args.out)
