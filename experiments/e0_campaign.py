"""Reproduce the fixed E0 PASS 01 matrix and measure native C trajectories."""

import argparse
import csv
import gzip
import hashlib
import io
from pathlib import Path
import subprocess


CELLS = 16
RECORD = 3 * CELLS
TICKS = 1024
VARIANTS = ("control", "no-charge", "isolated", "low-gain", "inhibit-half", "inhibit-full")


def cases():
    yield "silence", 1, 128
    yield "high", 1, 128
    for amplitude in (4, 8, 16, 32, 64, 128, 255):
        yield "pulse", 1, amplitude
    for scenario in ("pair8", "pair64", "periodic"):
        yield scenario, 1, 128
    for seed in range(1, 11):
        yield "random", seed, 128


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


def measure(data, scenario, foil):
    if len(data) != RECORD * TICKS:
        raise ValueError(f"{scenario}: expected {RECORD * TICKS} bytes, got {len(data)}")
    initial = bytes([255 if scenario == "high" else 0]) * (2 * CELLS)
    states = [initial]
    fields = bytearray()
    events = last_input = active = signal_sum = charge_sum = saturated = 0
    peak_cell = peak_sum = spatial_num = spatial_den = 0
    first_top_x = first_top_xr = None
    for tick in range(1, TICKS + 1):
        pos = (tick - 1) * RECORD
        inputs = data[pos:pos + CELLS]
        state = data[pos + CELLS:pos + RECORD]
        fields.extend(inputs)
        states.append(state)
        if any(inputs):
            events += 1
            last_input = tick
        x = state[::2]
        total = sum(x)
        active += total > 0
        signal_sum += total
        charge_sum += sum(state[1::2])
        peak_cell = max(peak_cell, max(x))
        peak_sum = max(peak_sum, total)
        at_top = x.count(255)
        saturated += at_top
        if at_top == CELLS and first_top_x is None:
            first_top_x = tick
        if state.count(255) == 2 * CELLS and first_top_xr is None:
            first_top_xr = tick
        spatial_num += CELLS * sum(a * b for a, b in zip(x, x[1:] + x[:1])) - total * total
        spatial_den += CELLS * sum(a * a for a in x) - total * total

    outcome, begin, period = silent_orbit(states, last_input)
    zero_delay = None
    if last_input:
        zero_delay = next((t - last_input for t in range(last_input, TICKS + 1)
                           if not any(states[t][::2])), None)

    second_delta = peak_delta = total_delta = None
    if scenario in ("pair8", "pair64"):
        probe = 9 if scenario == "pair8" else 65
        if foil is None or states[:probe] != foil[:probe]:
            raise ValueError(f"{scenario}: unmatched pre-probe history")
        deltas = [sum(abs(a - b) for a, b in zip(state[::2], other[::2]))
                  for state, other in zip(states[probe:], foil[probe:])]
        second_delta, peak_delta, total_delta = deltas[0], max(deltas), sum(deltas)
    distinct = len(set(states))
    metrics = dict(
        input_events=events, last_input_tick=last_input or None, active_ticks=active,
        signal_sum=signal_sum, charge_sum=charge_sum, peak_cell=peak_cell, peak_sum=peak_sum,
        saturated_cell_ticks=saturated, cell_ticks=TICKS * CELLS,
        first_all_signal_255=first_top_x, first_all_signal_charge_255=first_top_xr,
        distinct_states=distinct, repeat_visits=len(states) - distinct,
        spatial_num=spatial_num, spatial_den=spatial_den,
        delay_to_zero_signal=zero_delay, silent_outcome=outcome, orbit_start=begin,
        orbit_period=period, second_delta=second_delta, peak_delta=peak_delta,
        total_delta=total_delta, input_sha256=hashlib.sha256(fields).hexdigest(),
        trace_sha256=hashlib.sha256(data).hexdigest(),
    )
    return metrics, states


def run_campaign(runner, output):
    rows = []
    input_hashes = {}
    archive = io.BytesIO()
    with gzip.GzipFile(fileobj=archive, mode="wb", mtime=0) as compressed:
        for variant in VARIANTS:
            foil = None
            for scenario, seed, amplitude in cases():
                command = [str(runner), variant, scenario, str(seed), str(TICKS),
                           str(amplitude), "packed"]
                data = subprocess.run(command, check=True, stdout=subprocess.PIPE).stdout
                metrics, states = measure(data, scenario, foil)
                key = scenario, seed, amplitude
                expected = input_hashes.setdefault(key, metrics["input_sha256"])
                if expected != metrics["input_sha256"]:
                    raise ValueError(f"{variant} {key}: unmatched inputs")
                if scenario == "pulse" and amplitude == 128:
                    foil = states
                compressed.write(data)
                rows.append(dict(variant=variant, scenario=scenario, seed=seed,
                                 ticks=TICKS, amplitude=amplitude, **metrics))
    output.mkdir(parents=True, exist_ok=True)
    with (output / "summary.csv").open("w", newline="", encoding="ascii") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (output / "traces.bin.gz").write_bytes(archive.getvalue())
    print(f"{len(rows)} runs, {TICKS} ticks each. Wrote summary.csv and traces.bin.gz to {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runner", type=Path, required=True, help="path to the native C runner")
    parser.add_argument("--out", type=Path, required=True, help="output directory")
    args = parser.parse_args()
    run_campaign(args.runner.resolve(), args.out)
