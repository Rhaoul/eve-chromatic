"""Run and independently verify the E0 PASS 01b inhibition-sweep campaign."""

import argparse
import csv
import gzip
import hashlib
import io
from pathlib import Path
import subprocess


CELLS = 16
STATE_BYTES = 2 * CELLS
RECORD_BYTES = 3 * CELLS
TICKS = 1024
TRAJ_BYTES = STATE_BYTES + TICKS * RECORD_BYTES
K_VALUES = (2, 3, 4, 5, 6, 7, 8)
AMPLITUDE = 128

REEX_CONFIG = {
    "reex-same-8": ("topo-single", 9),
    "reex-same-16": ("topo-single", 17),
    "reex-same-32": ("topo-single", 33),
    "reex-same-64": ("topo-single", 65),
    "reex-opp-8": ("topo-single", 9),
    "reex-opp-16": ("topo-single", 17),
    "reex-opp-32": ("topo-single", 33),
    "reex-opp-64": ("topo-single", 65),
    "reex-mid-8": ("topo-antipodal", 9),
    "reex-mid-16": ("topo-antipodal", 17),
    "reex-mid-32": ("topo-antipodal", 33),
    "reex-mid-64": ("topo-antipodal", 65),
}


def cases():
    for scenario in ("init-high", "init-high-cold", "init-half-ring", "init-alt", "init-grad"):
        yield "A", scenario, 1
    for seed in range(101, 109):
        yield "A", "init-rand", seed
    for scenario in ("topo-single", "topo-pair-adj", "topo-antipodal", "topo-quad",
                     "topo-half", "topo-all", "topo-wave"):
        yield "B", scenario, 1
    for seed in range(201, 209):
        yield "B", "topo-random-field", seed
    for scenario in REEX_CONFIG:
        yield "C", scenario, 1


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


def py_simulate(k, scenario, seed):
    """Independent Python implementation of PASS 01b transitions and stimuli."""
    rng = seed & 0xFFFFFFFF
    x = [0] * CELLS
    r = [0] * CELLS
    if scenario == "init-high":
        x = [255] * CELLS
        r = [255] * CELLS
    elif scenario == "init-high-cold":
        x = [255] * CELLS
    elif scenario == "init-half-ring":
        for i in range(8):
            x[i] = 255
            r[i] = 255
    elif scenario == "init-alt":
        for i in range(CELLS):
            if i % 2 == 0:
                x[i] = 255
            else:
                r[i] = 255
    elif scenario == "init-grad":
        for i in range(CELLS):
            x[i] = 16 * i
            r[i] = 16 * (15 - i)
    elif scenario == "init-rand":
        for i in range(CELLS):
            rng = xorshift32(rng)
            x[i] = rng & 255
            rng = xorshift32(rng)
            r[i] = rng & 255

    out = bytearray()
    for i in range(CELLS):
        out.append(x[i])
        out.append(r[i])

    for tick in range(1, TICKS + 1):
        u = [0] * CELLS
        if scenario == "topo-single":
            if tick == 1:
                u[0] = AMPLITUDE
        elif scenario == "topo-pair-adj":
            if tick == 1:
                u[0] = u[1] = AMPLITUDE
        elif scenario == "topo-antipodal":
            if tick == 1:
                u[0] = u[8] = AMPLITUDE
        elif scenario == "topo-quad":
            if tick == 1:
                u[0] = u[4] = u[8] = u[12] = AMPLITUDE
        elif scenario == "topo-half":
            if tick == 1:
                for i in range(8):
                    u[i] = AMPLITUDE
        elif scenario == "topo-all":
            if tick == 1:
                for i in range(CELLS):
                    u[i] = AMPLITUDE
        elif scenario == "topo-wave":
            if 1 <= tick <= 32:
                u[(tick - 1) & 15] = AMPLITUDE
        elif scenario == "topo-random-field":
            if tick <= 256:
                for i in range(CELLS):
                    rng = xorshift32(rng)
                    if (rng & 31) == 0:
                        u[i] = AMPLITUDE
        elif scenario.startswith("reex-same-"):
            probe = REEX_CONFIG[scenario][1]
            if tick == 1 or tick == probe:
                u[0] = AMPLITUDE
        elif scenario.startswith("reex-opp-"):
            probe = REEX_CONFIG[scenario][1]
            if tick == 1:
                u[0] = AMPLITUDE
            if tick == probe:
                u[8] = AMPLITUDE
        elif scenario.startswith("reex-mid-"):
            probe = REEX_CONFIG[scenario][1]
            if tick == 1:
                u[0] = u[8] = AMPLITUDE
            if tick == probe:
                u[4] = AMPLITUDE

        nx = [0] * CELLS
        nr = [0] * CELLS
        for i in range(CELLS):
            left = (i - 1) % CELLS
            right = (i + 1) % CELLS
            drive = (x[left] + x[right]) // 2 + (x[i] // 2) + u[i] - ((k * r[i]) // 8) - 4
            nx[i] = clip8(drive)
            nr[i] = clip8(r[i] - 8 + (nx[i] // 8))
        x, r = nx, nr
        out.extend(u)
        for i in range(CELLS):
            out.append(x[i])
            out.append(r[i])
    return bytes(out)


def silent_orbit(states, start):
    seen = {}
    for tick in range(start, len(states)):
        state = states[tick]
        if state in seen:
            begin = seen[state]
            period = tick - begin
            if period > 1:
                outcome = "cycle"
            elif not any(state):
                outcome = "rest"
            elif min(state[::2]) == 255:
                outcome = "high-lock"
            else:
                outcome = "other-fixed"
            return outcome, begin, period
        seen[state] = tick
    return "censored", None, None


def measure(data, scenario, foils):
    if len(data) != TRAJ_BYTES:
        raise ValueError(f"{scenario}: expected {TRAJ_BYTES} bytes, got {len(data)}")
    initial = data[:STATE_BYTES]
    states = [initial]
    fields = bytearray()
    events = last_input = active = signal_sum = charge_sum = saturated = 0
    peak_cell = peak_sum = spatial_num = spatial_den = 0
    reached = [False] * CELLS

    for tick in range(1, TICKS + 1):
        pos = STATE_BYTES + (tick - 1) * RECORD_BYTES
        inputs = data[pos:pos + CELLS]
        state = data[pos + CELLS:pos + RECORD_BYTES]
        fields.extend(inputs)
        states.append(state)
        if any(inputs):
            events += 1
            last_input = tick
        x = state[::2]
        for idx, val in enumerate(x):
            if val > 0:
                reached[idx] = True
        total = sum(x)
        active += total > 0
        signal_sum += total
        charge_sum += sum(state[1::2])
        peak_cell = max(peak_cell, max(x))
        peak_sum = max(peak_sum, total)
        saturated += x.count(255)
        spatial_num += CELLS * sum(a * b for a, b in zip(x, x[1:] + x[:1])) - total * total
        spatial_den += CELLS * sum(a * a for a in x) - total * total

    outcome, begin, period = silent_orbit(states, last_input)
    zero_delay = next((t - last_input for t in range(last_input, TICKS + 1)
                       if not any(states[t][::2])), None)
    rest_delay = next((t - last_input for t in range(last_input, TICKS + 1)
                       if not any(states[t])), None)

    probe_delta = peak_delta = total_delta = None
    if scenario in REEX_CONFIG:
        foil_name, probe = REEX_CONFIG[scenario]
        foil = foils[foil_name]
        if states[:probe] != foil[:probe]:
            raise ValueError(f"{scenario}: unmatched pre-probe history against {foil_name}")
        deltas = [sum(abs(a - b) for a, b in zip(s[::2], f[::2]))
                  for s, f in zip(states[probe:], foil[probe:])]
        probe_delta, peak_delta, total_delta = deltas[0], max(deltas), sum(deltas)

    distinct = len(set(states))
    return dict(
        input_events=events,
        last_input_tick=last_input or None,
        active_ticks=active,
        reached_cells=sum(reached),
        signal_sum=signal_sum,
        charge_sum=charge_sum,
        peak_cell=peak_cell,
        peak_sum=peak_sum,
        saturated_cell_ticks=saturated,
        distinct_states=distinct,
        spatial_num=spatial_num,
        spatial_den=spatial_den,
        delay_to_zero_signal=zero_delay,
        delay_to_full_rest=rest_delay,
        silent_outcome=outcome,
        orbit_start=begin,
        orbit_period=period,
        probe_delta=probe_delta,
        peak_delta=peak_delta,
        total_delta=total_delta,
        init_sha256=hashlib.sha256(initial).hexdigest(),
        input_sha256=hashlib.sha256(fields).hexdigest(),
        trace_sha256=hashlib.sha256(data).hexdigest(),
    ), states


def verify_pass01_anchors(pass01_dir, trajectories):
    """Cross-check overlapping trajectories against PASS 01 archive."""
    summary_path = pass01_dir / "summary.csv"
    traces_path = pass01_dir / "traces.bin.gz"
    if not summary_path.exists() or not traces_path.exists():
        raise FileNotFoundError(f"PASS 01 archive missing in {pass01_dir}")
    raw = gzip.open(traces_path, "rb").read()
    step_bytes = TICKS * RECORD_BYTES
    anchors = {}
    with summary_path.open("r", encoding="ascii", newline="") as handle:
        for idx, row in enumerate(csv.DictReader(handle)):
            key = (row["variant"], row["scenario"], int(row["amplitude"]))
            anchors[key] = raw[idx * step_bytes:(idx + 1) * step_bytes]

    mapping = [
        (2, "control"),
        (4, "inhibit-half"),
        (8, "inhibit-full"),
    ]
    scen_map = [
        ("init-high", "high", 128),
        ("topo-single", "pulse", 128),
        ("reex-same-8", "pair8", 128),
        ("reex-same-64", "pair64", 128),
    ]
    checked = 0
    for k, variant in mapping:
        for p1b_scen, p1_scen, amp in scen_map:
            actual = trajectories[(k, p1b_scen, 1)][STATE_BYTES:]
            expected = anchors[(variant, p1_scen, amp)]
            if actual != expected:
                raise ValueError(f"PASS 01 anchor mismatch: k={k} ({variant}) {p1b_scen} vs {p1_scen}")
            checked += 1
    return checked


def run_campaign(runner, output, pass01_dir):
    rows = []
    scenario_hashes = {}
    trajectories = {}
    archive = io.BytesIO()

    with gzip.GzipFile(fileobj=archive, mode="wb", mtime=0) as compressed:
        for k in K_VALUES:
            foils = {}
            for section, scenario, seed in cases():
                cmd = [str(runner), str(k), scenario, str(seed), str(TICKS),
                       str(AMPLITUDE), "packed"]
                data = subprocess.run(cmd, check=True, stdout=subprocess.PIPE).stdout
                expected = py_simulate(k, scenario, seed)
                if data != expected:
                    raise ValueError(f"Python/C mismatch at k={k} {scenario} seed={seed}")
                metrics, states = measure(data, scenario, foils)
                key = (scenario, seed)
                pair_hash = (metrics["init_sha256"], metrics["input_sha256"])
                ref_hash = scenario_hashes.setdefault(key, pair_hash)
                if ref_hash != pair_hash:
                    raise ValueError(f"Unmatched init/input for k={k} {key}")
                if scenario in ("topo-single", "topo-antipodal"):
                    foils[scenario] = states
                trajectories[(k, scenario, seed)] = data
                compressed.write(data)
                rows.append(dict(k=k, section=section, scenario=scenario, seed=seed,
                                 ticks=TICKS, amplitude=AMPLITUDE, **metrics))

    anchors_checked = verify_pass01_anchors(pass01_dir, trajectories)

    output.mkdir(parents=True, exist_ok=True)
    with (output / "summary.csv").open("w", newline="", encoding="ascii") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (output / "traces.bin.gz").write_bytes(archive.getvalue())
    uncompressed = gzip.open(output / "traces.bin.gz", "rb").read()
    sha = hashlib.sha256(uncompressed).hexdigest()
    print(f"{len(rows)} runs, {TICKS} ticks each. Python parity OK. "
          f"{anchors_checked} PASS 01 anchors matched.")
    print(f"Uncompressed bytes: {len(uncompressed)} | SHA-256: {sha}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--pass01", type=Path, default=Path("docs/reports/data/pass01"))
    args = parser.parse_args()
    run_campaign(args.runner.resolve(), args.out, args.pass01)
