"""Exact per-tick, paired and per-trajectory metrics. No fitting."""

import csv
import gzip
import json
import hashlib
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
import sys

root = Path(sys.argv[1])
meta = json.loads((root / "parity.json").read_text())
raw = gzip.decompress((root / "runs.csv.gz").read_bytes())
if hashlib.sha256(raw).hexdigest() != meta["csv_sha256"]:
    raise ValueError("CSV mismatch")
traces = {}
for z in meta["tests"]:
    n, h, b, d = (z[k] for k in ("seed", "history", "dose", "delay"))
    path = root / f"{n}-{h}-{b}-{d}.bin"
    if path.exists():
        trace = path.read_bytes()
        if hashlib.sha256(trace).hexdigest() != z["sha256"]:
            raise ValueError("trace mismatch")
        traces[str(n), h + str(b), str(d)] = trace

names = "MZAFXQEHS"
counts = defaultdict(Counter)
paired = defaultdict(Counter)
seeds = defaultdict(set)
vectors = {k: defaultdict(Counter) for k in "NXQEH"}
records = csv.reader(raw.decode().splitlines())
next(records)
checked = 0


def mask(indices):
    return f"{sum(1 << (i - 1) for i in indices):08x}"


with (root / "trials.csv").open("w", newline="") as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(["seed", "case", "d", "direction", "target", *names])
    for key, group in groupby(records, lambda row: tuple(row[:3])):
        seed, case, d = key
        targets = set()
        alarms = {k: set() for k in names}
        for i, r in enumerate(group, 1):
            if i != int(r[3]):
                raise ValueError("order")
            flags, bits = map(int, r[4:6])
            now, prev = tuple(map(int, r[6:13])), tuple(map(int, r[13:20]))
            if key in traces:
                trace = traces[key]
                tick = len(trace) // 148 - 514 + int(d) + i
                for lag, obs in [(1, now), (2, prev)]:
                    offset = 148 * (tick - lag - 1)
                    if obs != tuple(trace[offset + k] for k in (0, 1, 2, 64, 3, 60, 4)):
                        raise ValueError("local state")
                expected = sum(
                    (trace[148 * (tick - 3 - j)] >= 64) << j for j in range(8)
                )
                if expected != bits:
                    raise ValueError("SM83 history")
                checked += 1
            n, j, u, v = (int(z) != 0 for z in r[20:24])
            label = int(n != j and u == j and v == n)
            if label != int(r[24]):
                raise ValueError("target")
            if label:
                targets.add(i)
            for k, extra in zip("NXQEH", [(), prev[:1], prev[:2], prev[:3], (bits,)]):
                vectors[k][now + extra][label] += 1
            for bit, name in enumerate(names):
                if flags & (1 << bit):
                    alarms[name].add(i)
        if i != 32:
            raise ValueError("length")
        direction = ("X" if n else "A") + ("X" if j else "A")
        writer.writerow(
            [*key, direction, mask(targets), *[mask(alarms[k]) for k in names]]
        )
        for sub in ("all", case, direction, case + "_" + direction, "seed_" + seed):
            for name, a in alarms.items():
                fp = a - targets
                tp = a & targets
                counts[sub, name].update(
                    TP=len(tp),
                    FP=len(fp),
                    TN=32 - len(a | targets),
                    FN=len(targets - a),
                    trials=1,
                    negative_trials=int(not targets),
                    negative_alerted=int(not targets and bool(a)),
                    any_FP=int(bool(fp)),
                    found=int(bool(tp)),
                    first_correct=int(min(a, default=0) in targets),
                    preceded=int(bool(tp) and min(a) < min(tp)),
                )
                for tag, flag in [
                    ("all", True),
                    ("positive", targets),
                    ("hit", tp),
                    ("false", fp),
                ]:
                    if flag:
                        seeds[sub, name, tag].add(seed)
                if sub == "all" or sub == case:
                    for ref in "MZAF":
                        gained = a - alarms[ref]
                        lost = alarms[ref] - a
                        paired[sub, name, ref].update(
                            TP_added=len(gained & targets),
                            TP_lost=len(lost & targets),
                            FP_added=len(gained - targets),
                            FP_removed=len(lost - targets),
                        )
if checked != 32 * len(traces) or counts["all", "M"]["trials"] != 10240:
    raise ValueError("coverage")
print(len(traces), sum(z["ticks"] for z in meta["tests"]), checked)


def ratio(a, b):
    return "" if not b else f"{100 * a / b:.5f}"


with (root / "scores.csv").open("w", newline="") as file:
    writer = csv.writer(file, lineterminator="\n")
    tags = ["all", "positive", "hit", "false"]
    writer.writerow(
        [
            "group",
            "rule",
            *counts["all", "M"].keys(),
            *["seeds_" + k for k in tags],
            "recall_pct",
            "precision_pct",
            "fpr_pct",
            "negative_alerted_pct",
        ]
    )
    for (sub, name), c in sorted(counts.items()):
        tp, fp = c["TP"], c["FP"]
        writer.writerow(
            [
                sub,
                name,
                *c.values(),
                *[len(seeds[sub, name, k]) for k in tags],
                ratio(tp, tp + c["FN"]),
                ratio(tp, tp + fp),
                ratio(fp, fp + c["TN"]),
                ratio(c["negative_alerted"], c["negative_trials"]),
            ]
        )
with (root / "paired.csv").open("w", newline="") as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(["group", "rule", "reference", *paired["all", "X", "F"].keys()])
    for key, c in sorted(paired.items()):
        writer.writerow([*key, *c.values()])
with (
    (root / "conflicts.csv").open("w", newline="") as file,
    (root / "ambiguity.csv").open("w", newline="") as stats,
):
    writer = csv.writer(file, lineterminator="\n")
    summary = csv.writer(stats, lineterminator="\n")
    writer.writerow("representation x q e r w g h extra negatives positives".split())
    summary.writerow(
        "representation states mixed positives negatives min_errors".split()
    )
    for k, states in vectors.items():
        mixed = [(state, c) for state, c in states.items() if c[1] and c[0]]
        summary.writerow(
            [
                k,
                len(states),
                len(mixed),
                sum(c[1] for state, c in mixed),
                sum(c[0] for state, c in mixed),
                sum(min(c.values()) for state, c in mixed),
            ]
        )
        for state, c in mixed:
            writer.writerow([k, *state[:7], " ".join(map(str, state[7:])), c[0], c[1]])
