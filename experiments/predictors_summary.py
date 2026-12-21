"""Exact timing confusion matrices, trajectory alerts and identical input conflicts."""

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
print("SM83", len(meta["tests"]), sum(t["ticks"] for t in meta["tests"]))
names = "EMZLRBA"
counts = defaultdict(Counter)
seeds = defaultdict(set)
vectors = [defaultdict(Counter), defaultdict(Counter)]
obs_hash = hashlib.sha256()
trajectories = Counter()
records = csv.reader(raw.decode().splitlines())
next(records)
traces = {}
for test in meta["tests"]:
    number, h, b, d = (test[k] for k in ("seed", "history", "dose", "delay"))
    path = root / f"{number}-{h}-{b}-{d}.bin"
    if path.exists():
        trace = path.read_bytes()
        if hashlib.sha256(trace).hexdigest() != test["sha256"]:
            raise ValueError("trace mismatch")
        traces[str(number), h + str(b), str(d)] = trace
checked = 0


def mask32(indices):
    return f"{sum(1 << (i - 1) for i in indices):08x}"


details = []
for (seed, case, d), group in groupby(records, lambda row: row[:3]):
    targets = set()
    alarms = [set() for _ in names]
    unilateral = set()
    for i, r in enumerate(group, 1):
        if i != int(r[3]):
            raise ValueError("order")
        obs_hash.update((",".join(r[4:19]) + "\n").encode())
        if (seed, case, d) in traces:
            trace = traces[seed, case, d]
            for lag in (1, 2):
                offset = len(trace) - 148 * (515 - int(d) - i + lag)
                expected = [trace[offset + k] for k in (0, 1, 2, 64, 3, 60, 4)]
                if expected != list(map(int, r[5 + 7 * (lag - 1) : 5 + 7 * lag])):
                    raise ValueError("SM83 observations")
            checked += 1
        mask = int(r[4])
        n, j, u, v = (int(z) != 0 for z in r[19:23])
        label = int(n != j and u == j and v == n)
        if label != int(r[23]):
            raise ValueError("target")
        if label:
            targets.add(i)
        if n == j and (u != n or v != j):
            unilateral.add(i)
        for k in range(2):
            vectors[k][tuple(r[5 + k * 7 : 12 + k * 7])][label] += 1
        for bit, a in enumerate(alarms):
            if mask & (1 << bit):
                a.add(i)
    if i != 32:
        raise ValueError("length")
    direction = ("X" if n else "A") + ("X" if j else "A")
    details.append(
        [seed, case, d, direction, mask32(targets), *[mask32(a) for a in alarms]]
    )
    trajectories[len(targets)] += 1
    for sub in ("all", case, direction, case + "_" + direction, "seed_" + seed):
        for name, a in zip(names, alarms):
            key = sub, name
            c = counts[key]
            fp = a - targets
            tp = a & targets
            c.update(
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
                unilateral=len(unilateral),
                unilateral_FP=len(unilateral & a),
            )
            for tag, flag in [
                ("all", True),
                ("positive", targets),
                ("hit", tp),
                ("false", fp),
            ]:
                if flag:
                    seeds[key, tag].add(seed)
if obs_hash.hexdigest() != meta["alerts_sha256"] or sum(trajectories.values()) != 10240:
    raise ValueError("alerts or grid")
print("targets per trial", trajectories)
print("local SM83 comparisons", checked)
if checked != 32 * len(traces):
    raise ValueError("SM83 coverage")
with (root / "trials.csv").open("w", newline="") as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(["seed", "case", "d", "direction", "target", *names])
    writer.writerows(details)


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
    for key, c in sorted(counts.items()):
        tp, fp = c["TP"], c["FP"]
        writer.writerow(
            [
                *key,
                *c.values(),
                *[len(seeds[key, k]) for k in tags],
                ratio(tp, tp + c["FN"]),
                ratio(tp, tp + fp),
                ratio(fp, fp + c["TN"]),
                ratio(c["negative_alerted"], c["negative_trials"]),
            ]
        )
with (root / "conflicts.csv").open("w", newline="") as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow("lag x q e r w g h negatives positives".split())
    for k, states in enumerate(vectors, 1):
        mixed = [(state, c) for state, c in states.items() if c[1] and c[0]]
        print(
            "lag",
            k,
            "distinct",
            len(states),
            "mixed",
            len(mixed),
            "positive",
            sum(c[1] for state, c in mixed),
            "negative",
            sum(c[0] for state, c in mixed),
        )
        for state, c in mixed:
            writer.writerow([k, *state, c[0], c[1]])
