"""Run and independently verify the E1b PASS 02b neutral-gain metabolism campaign."""

import argparse
import csv
import gzip
import hashlib
import io
from pathlib import Path
import subprocess


CELLS = 16
POOL_MAX = 64
HEADER_BYTES = 4 * CELLS
RECORD_BYTES = 9 * CELLS
TICKS = 1024
TRAJ_BYTES = HEADER_BYTES + TICKS * RECORD_BYTES

LAWS = ("regulated", "regulated-inhibit", "unregulated", "no-metabolic-drive")


def cases():
    for scenario in ("starved", "steady-rich", "steady-tight", "steady-scarce",
                     "steady-minimal", "famine-32", "famine-64", "famine-128",
                     "famine-half-64", "shock-single", "shock-all", "periodic-shock"):
        yield scenario, 1
    for seed in range(301, 309):
        yield "random-shock", seed
    yield "cold-start", 1


def xorshift32(rng):
    rng = (rng ^ ((rng << 13) & 0xFFFFFFFF)) & 0xFFFFFFFF
    rng = (rng ^ (rng >> 17)) & 0xFFFFFFFF
    rng = (rng ^ ((rng << 5) & 0xFFFFFFFF)) & 0xFFFFFFFF
    return rng


def clip8(val):
    if val < 0:
        return 0
    if val > 255:
        return 255
    return val


def py_simulate(law, scenario, seed):
    """Independent Python implementation of PASS 02b transitions and environment."""
    rng = seed & 0xFFFFFFFF
    r = [0] * CELLS
    if scenario == "cold-start":
        x = [16] * CELLS
        e = [64] * CELLS
        pool = [32] * CELLS
    else:
        x = [64] * CELLS
        e = [128] * CELLS
        pool = [0 if scenario == "starved" else 32] * CELLS

    out = bytearray()
    for i in range(CELLS):
        out.extend((x[i], r[i], e[i]))
    out.extend(pool)

    for tick in range(1, TICKS + 1):
        u = [0] * CELLS
        if scenario == "starved":
            regen = [0] * CELLS
        elif scenario == "steady-rich":
            regen = [8] * CELLS
        elif scenario == "steady-scarce":
            regen = [4] * CELLS
        elif scenario == "steady-minimal":
            regen = [3] * CELLS
        else:
            regen = [6] * CELLS

        if scenario == "famine-32" and 257 <= tick <= 288:
            regen = [0] * CELLS
        elif scenario == "famine-64" and 257 <= tick <= 320:
            regen = [0] * CELLS
        elif scenario == "famine-128" and 257 <= tick <= 384:
            regen = [0] * CELLS
        elif scenario == "famine-half-64" and 257 <= tick <= 320:
            for i in range(8):
                regen[i] = 0
        elif scenario == "shock-single" and tick == 257:
            u[0] = 128
        elif scenario == "shock-all" and tick == 257:
            u = [128] * CELLS
        elif scenario == "periodic-shock" and 257 <= tick <= 737 and (tick - 257) % 32 == 0:
            u[0] = 128
        elif scenario == "random-shock" and 257 <= tick <= 768:
            for i in range(CELLS):
                rng = xorshift32(rng)
                if (rng & 31) == 0:
                    u[i] = 128

        nx = [0] * CELLS
        nr = [0] * CELLS
        ne = [0] * CELLS
        uptake = [0] * CELLS
        c_basal = [0] * CELLS
        c_act = [0] * CELLS
        regen_app = [0] * CELLS

        for i in range(CELLS):
            demand = 0 if x[i] == 0 else min(12, x[i] // 16 + 4)
            up = min(demand, pool[i], 255 - e[i])
            e_mid = e[i] + up
            cb = min(e_mid, 2)
            e_avail = e_mid - cb
            if e_avail == 0:
                x_next = 0
                ca = 0
            else:
                left = (i - 1) % CELLS
                right = (i + 1) % CELLS
                diffuse = (x[left] + x[right] + 2 * x[i]) // 4
                drive = diffuse - (x[i] // 4) + u[i] - 4
                if law == "regulated-inhibit":
                    drive -= r[i] // 4
                if law in ("regulated", "regulated-inhibit"):
                    drive += e_avail // 8 + 4
                elif law == "unregulated":
                    drive += 20
                raw_x = clip8(drive)
                if raw_x // 16 > e_avail:
                    x_next = 16 * e_avail + 15
                else:
                    x_next = raw_x
                ca = x_next // 16
            nx[i] = x_next
            ne[i] = e_avail - ca
            nr[i] = clip8(r[i] - 8 + x_next // 8) if law == "regulated-inhibit" else 0
            uptake[i] = up
            c_basal[i] = cb
            c_act[i] = ca

        npool = [0] * CELLS
        for i in range(CELLS):
            after = pool[i] - uptake[i]
            add = min(regen[i], POOL_MAX - after)
            npool[i] = after + add
            regen_app[i] = add

        x, r, e, pool = nx, nr, ne, npool
        out.extend(u)
        out.extend(uptake)
        out.extend(c_basal)
        out.extend(c_act)
        out.extend(regen_app)
        for i in range(CELLS):
            out.extend((x[i], r[i], e[i]))
        out.extend(pool)

    return bytes(out)


def measure(data, steady_ref=None):
    if len(data) != TRAJ_BYTES:
        raise ValueError(f"Expected {TRAJ_BYTES} bytes, got {len(data)}")
    init_cells = data[:3 * CELLS]
    init_pool = data[3 * CELLS:HEADER_BYTES]
    e_start = sum(init_cells[2::3])
    pool_start = sum(init_pool)

    states = {init_cells}
    viable = strict_viable = saturated = 0
    first_exit = extinct_tick = None
    total_uptake = total_basal = total_act = total_regen = 0
    sum_signal_all = sum_energy_all = 0
    min_energy_cell = min(init_cells[2::3])
    last_viable = False
    tail_x = []
    tail_e = []
    inputs_hash = hashlib.sha256()

    e_prev = e_start
    pool_prev = pool_start
    conservation_ok = True

    for tick in range(1, TICKS + 1):
        pos = HEADER_BYTES + (tick - 1) * RECORD_BYTES
        u = data[pos:pos + CELLS]
        up = data[pos + CELLS:pos + 2 * CELLS]
        cb = data[pos + 2 * CELLS:pos + 3 * CELLS]
        ca = data[pos + 3 * CELLS:pos + 4 * CELLS]
        rg = data[pos + 4 * CELLS:pos + 5 * CELLS]
        cells = data[pos + 5 * CELLS:pos + 8 * CELLS]
        pool = data[pos + 8 * CELLS:pos + 9 * CELLS]

        inputs_hash.update(u)
        states.add(cells)
        x = cells[0::3]
        e = cells[2::3]

        sx = sum(x)
        se = sum(e)
        sp = sum(pool)
        su = sum(up)
        sb = sum(cb)
        sa = sum(ca)
        sr = sum(rg)

        if se - e_prev != su - sb - sa:
            conservation_ok = False
        if sp - pool_prev != sr - su:
            conservation_ok = False
        e_prev = se
        pool_prev = sp

        total_uptake += su
        total_basal += sb
        total_act += sa
        total_regen += sr
        sum_signal_all += sx
        sum_energy_all += se
        min_energy_cell = min(min_energy_cell, min(e))
        sat_now = x.count(255)
        saturated += sat_now

        is_viable = (sx > 0) and (sat_now < CELLS) and (se > 0)
        is_strict = is_viable and (max(x) < 255) and (min(e) > 0)
        if is_viable:
            viable += 1
        elif first_exit is None:
            first_exit = tick
        if is_strict:
            strict_viable += 1
        if sx == 0 and extinct_tick is None:
            extinct_tick = tick
        if tick == TICKS:
            last_viable = is_viable
        if tick >= 897:
            tail_x.append(sx)
            tail_e.append(se)

    if e_prev - e_start != total_uptake - total_basal - total_act:
        conservation_ok = False
    if pool_prev - pool_start != total_regen - total_uptake:
        conservation_ok = False

    tail_mean_x = sum(tail_x) / len(tail_x)
    tail_mean_e = sum(tail_e) / len(tail_e)
    delta_tail_x = delta_tail_e = None
    if steady_ref is not None:
        delta_tail_x = round(tail_mean_x - steady_ref[0], 3)
        delta_tail_e = round(tail_mean_e - steady_ref[1], 3)

    return dict(
        viable_ticks=viable,
        strict_viable_ticks=strict_viable,
        first_exit_viable=first_exit,
        alive_at_end=int(last_viable),
        extinct_tick=extinct_tick,
        mean_signal=round(sum_signal_all / (TICKS * CELLS), 3),
        mean_energy=round(sum_energy_all / (TICKS * CELLS), 3),
        min_energy=min_energy_cell,
        saturated_cell_ticks=saturated,
        distinct_states=len(states),
        tail_mean_sum_x=round(tail_mean_x, 3),
        tail_mean_sum_e=round(tail_mean_e, 3),
        delta_tail_sum_x=delta_tail_x,
        delta_tail_sum_e=delta_tail_e,
        e_start=e_start,
        e_end=e_prev,
        pool_start=pool_start,
        pool_end=pool_prev,
        total_uptake=total_uptake,
        total_basal=total_basal,
        total_act=total_act,
        total_regen=total_regen,
        conservation_ok=int(conservation_ok),
        input_sha256=inputs_hash.hexdigest(),
        trace_sha256=hashlib.sha256(data).hexdigest(),
    ), (tail_mean_x, tail_mean_e)


def run_campaign(runner, output):
    rows = []
    input_hashes = {}
    archive = io.BytesIO()
    conservation_failures = 0

    with gzip.GzipFile(fileobj=archive, mode="wb", mtime=0) as compressed:
        for law in LAWS:
            steady_ref = None
            for scenario, seed in cases():
                cmd = [str(runner), law, scenario, str(seed), str(TICKS), "packed"]
                data = subprocess.run(cmd, check=True, stdout=subprocess.PIPE).stdout
                expected = py_simulate(law, scenario, seed)
                if data != expected:
                    raise ValueError(f"Python/C mismatch at {law} {scenario} seed={seed}")
                ref = steady_ref if scenario != "steady-tight" else None
                metrics, tail = measure(data, ref)
                if scenario == "steady-tight":
                    steady_ref = tail
                key = (scenario, seed)
                expected_hash = input_hashes.setdefault(key, metrics["input_sha256"])
                if expected_hash != metrics["input_sha256"]:
                    raise ValueError(f"Unmatched inputs for {law} {key}")
                if not metrics["conservation_ok"]:
                    conservation_failures += 1
                if scenario == "starved" and metrics["extinct_tick"] is None:
                    raise ValueError(f"Negative control failed: {law} did not extinguish in starved")
                compressed.write(data)
                rows.append(dict(law=law, scenario=scenario, seed=seed,
                                 ticks=TICKS, **metrics))

    if conservation_failures:
        raise ValueError(f"Conservation check failed on {conservation_failures} runs")

    output.mkdir(parents=True, exist_ok=True)
    with (output / "summary.csv").open("w", newline="", encoding="ascii") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (output / "traces.bin.gz").write_bytes(archive.getvalue())
    uncompressed = gzip.open(output / "traces.bin.gz", "rb").read()
    sha = hashlib.sha256(uncompressed).hexdigest()
    print(f"{len(rows)} runs, {TICKS} ticks each. Python parity OK. "
          f"Conservation OK ({len(rows)}/{len(rows)}). Starved negative control OK (4/4).")
    print(f"Uncompressed bytes: {len(uncompressed)} | SHA-256: {sha}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    run_campaign(args.runner.resolve(), args.out)
