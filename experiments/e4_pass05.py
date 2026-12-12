"""Run and independently verify the E4 PASS 05 individuation campaign."""

import argparse
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import random
import subprocess


CELLS = 16
POOL_MAX = 64
P1_END = 512
P2_END = 768
P3_END = 896
P3_TICKS = P3_END - P2_END
REC_BYTES = 4 * CELLS
TRAJ_BYTES = 2 * CELLS + P3_TICKS * REC_BYTES

ENVS = ("env-cw", "env-ccw", "env-hotspot0", "env-hotspot8")
SEEDS = tuple(range(601, 609))
ARMS = ("plastic", "frozen")
PROBE_OFFSETS = (0, 32, 64, 96)  # ticks 769, 801, 833, 865 (0-based in Phase 3)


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


def py_simulate(env, seed, arm):
    hot0 = (0, 0, 15, 1)
    hot8 = (8, 8, 7, 9)
    rng = seed & 0xFFFFFFFF
    pos = rng & 15
    x, r, e, w, pool = [64] * 16, [0] * 16, [128] * 16, [32] * 16, [32] * 16
    cons_ok = True
    events = 0

    for t in range(1, P1_END + 1):
        u = [0] * 16
        if ((t - 1) & 3) == 0:
            rng = xorshift32(rng)
            if env == "env-cw":
                pos = (pos + 1) & 15 if (rng & 3) != 0 else (rng >> 4) & 15
            elif env == "env-ccw":
                pos = (pos + 15) & 15 if (rng & 3) != 0 else (rng >> 4) & 15
            elif env == "env-hotspot0":
                pos = hot0[(rng >> 2) & 3] if (rng & 3) != 0 else (rng >> 4) & 15
            else:
                pos = hot8[(rng >> 2) & 3] if (rng & 3) != 0 else (rng >> 4) & 15
            u[pos] = 128
            events += 1
        x, r, e, w, pool, ok = py_step(x, r, e, w, pool, u, 6, arm == "plastic")
        cons_ok = cons_ok and ok

    if events != 128:
        raise ValueError("Impulse budget mismatch in Python simulation")

    for _ in range(P1_END + 1, P2_END + 1):
        x, r, e, w, pool, ok = py_step(x, r, e, w, pool, [0] * 16, 6, arm == "plastic")
        cons_ok = cons_ok and ok

    out = bytearray(w) + bytearray(x)
    for t in range(P2_END + 1, P3_END + 1):
        u = [0] * 16
        if t == 769:
            u[0] = 128
        elif t == 801:
            u[4] = 128
        elif t == 833:
            u[8] = 128
        elif t == 865:
            u[12] = 128
        x, r, e, w, pool, ok = py_step(x, r, e, w, pool, u, 6, False)
        cons_ok = cons_ok and ok
        out.extend(u)
        for i in range(16):
            out.extend((x[i], r[i], e[i]))

    return bytes(out), cons_ok


def extract_features(data):
    w768 = list(data[:CELLS])
    x768 = list(data[CELLS:2 * CELLS])
    sigs = []
    for t in range(P3_TICKS):
        pos = 2 * CELLS + t * REC_BYTES
        cells = data[pos + CELLS:pos + REC_BYTES]
        sigs.append(list(cells[0::3]))

    raw_vec = []
    rel_vec = []
    for off in PROBE_OFFSETS:
        base = x768 if off == 0 else sigs[off - 1]
        for dt in range(16):
            cur = sigs[off + dt]
            raw_vec.extend(cur)
            rel_vec.extend(c - b for c, b in zip(cur, base))
    return w768, raw_vec, rel_vec


def l1_matrix(vecs):
    n = len(vecs)
    mat = [[0] * n for _ in range(n)]
    for i in range(n):
        vi = vecs[i]
        for j in range(i + 1, n):
            d = sum(abs(a - b) for a, b in zip(vi, vecs[j]))
            mat[i][j] = mat[j][i] = d
    return mat


def sep_stats(mat, labels):
    intra = []
    inter = []
    n = len(labels)
    for i in range(n):
        for j in range(i + 1, n):
            if labels[i] == labels[j]:
                intra.append(mat[i][j])
            else:
                inter.append(mat[i][j])
    m_intra = sum(intra) / len(intra)
    m_inter = sum(inter) / len(inter)
    ratio = m_inter / m_intra if m_intra > 0 else None
    return m_intra, m_inter, ratio


def loo_1nn(mat, labels):
    n = len(labels)
    conf = {a: {b: 0 for b in ENVS} for a in ENVS}
    correct = 0
    for i in range(n):
        best_j = min((j for j in range(n) if j != i), key=lambda j: (mat[i][j], j))
        pred = labels[best_j]
        conf[labels[i]][pred] += 1
        if pred == labels[i]:
            correct += 1
    return correct, conf


def perm_test(mat, labels, observed_ratio, n_perm=1000, seed=700):
    rng = random.Random(seed)
    perm = list(labels)
    ge = 0
    for _ in range(n_perm):
        rng.shuffle(perm)
        _, _, r = sep_stats(mat, perm)
        if r is not None and r >= observed_ratio:
            ge += 1
    return (ge + 1) / (n_perm + 1)


def run_campaign(runner, output):
    rows = []
    by_arm = {arm: [] for arm in ARMS}
    archive = io.BytesIO()

    with gzip.GzipFile(fileobj=archive, mode="wb", mtime=0) as compressed:
        for arm in ARMS:
            for env in ENVS:
                for seed in SEEDS:
                    cmd = [str(runner), env, str(seed), arm]
                    data = subprocess.run(cmd, check=True, stdout=subprocess.PIPE).stdout
                    expected, cons_ok = py_simulate(env, seed, arm)
                    if not cons_ok:
                        raise ValueError(f"Conservation failed at {arm} {env} {seed}")
                    if data != expected:
                        raise ValueError(f"Python/C mismatch at {arm} {env} {seed}")
                    w768, raw_vec, rel_vec = extract_features(data)
                    bias = round(sum(v - 32 for v in w768) / CELLS, 3)
                    mad = round(sum(abs(v - 32) for v in w768) / CELLS, 3)
                    by_arm[arm].append((env, seed, w768, raw_vec, rel_vec))
                    compressed.write(data)
                    rows.append(dict(
                        arm=arm, env=env, seed=seed, impulses=128,
                        conservation_ok=1, w_bias=bias, w_mad=mad,
                        w_profile=" ".join(str(v) for v in w768),
                        trace_sha256=hashlib.sha256(data).hexdigest(),
                    ))

    analysis = {}
    for arm in ARMS:
        items = by_arm[arm]
        labels = [it[0] for it in items]
        m_w = l1_matrix([it[2] for it in items])
        m_raw = l1_matrix([it[3] for it in items])
        m_rel = l1_matrix([it[4] for it in items])

        w_in, w_out, w_rat = sep_stats(m_w, labels)
        r_in, r_out, r_rat = sep_stats(m_raw, labels)
        d_in, d_out, d_rat = sep_stats(m_rel, labels)
        acc_rel, conf_rel = loo_1nn(m_rel, labels)
        acc_raw, conf_raw = loo_1nn(m_raw, labels)
        p_rel = perm_test(m_rel, labels, d_rat)

        analysis[arm] = {
            "d_w": {"mean_intra": round(w_in, 2), "mean_inter": round(w_out, 2),
                    "sep_ratio": round(w_rat, 4) if w_rat is not None else None},
            "d_raw": {"mean_intra": round(r_in, 2), "mean_inter": round(r_out, 2),
                      "sep_ratio": round(r_rat, 4) if r_rat is not None else None,
                      "loo_1nn_correct": acc_raw, "loo_1nn_total": len(labels)},
            "d_rel": {"mean_intra": round(d_in, 2), "mean_inter": round(d_out, 2),
                      "sep_ratio": round(d_rat, 4) if d_rat is not None else None,
                      "p_perm": round(p_rel, 6),
                      "loo_1nn_correct": acc_rel, "loo_1nn_total": len(labels),
                      "confusion": conf_rel},
        }

    output.mkdir(parents=True, exist_ok=True)
    with (output / "summary.csv").open("w", newline="", encoding="ascii") as h:
        w = csv.DictWriter(h, fieldnames=rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (output / "analysis.json").write_text(json.dumps(analysis, indent=2) + "\n", encoding="ascii")
    (output / "traces.bin.gz").write_bytes(archive.getvalue())
    uncompressed = gzip.open(output / "traces.bin.gz", "rb").read()
    sha = hashlib.sha256(uncompressed).hexdigest()
    print(f"{len(rows)} runs verified. Python parity OK. Conservation OK ({len(rows)}/{len(rows)}).")
    print(f"Uncompressed bytes: {len(uncompressed)} | SHA-256: {sha}")
    print(json.dumps(analysis, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    run_campaign(args.runner.resolve(), args.out)
