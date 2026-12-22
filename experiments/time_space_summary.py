"""Report held-out metrics; thresholds and tables are never re-estimated here."""

import csv
import gzip
import json
import sys
from pathlib import Path
from collections import Counter, defaultdict
from itertools import groupby

from time_space import (
    CODES as ORIGINAL_CODES,
    SPLIT_CODES,
    LOW_CODES,
    HYBRID_CODES,
    SIZE_CODES,
    check,
    digest,
    features,
)

root = Path(sys.argv[1])
meta = json.loads((root / "parity.json").read_text())
train = json.loads((root / "calibration.json").read_text())
hybrid = "H" in train["tables"]
split = "MS" in train["tables"]
low = "VL" in train["tables"]
CODES = tuple(train["tables"])
check(
    CODES in (ORIGINAL_CODES, SPLIT_CODES, LOW_CODES, HYBRID_CODES, SIZE_CODES),
    "campaign",
)
series = CODES == SIZE_CODES
refs = ("M", "Z", "A", "E", "F", "B", "T1", "V1")
if series:
    refs = refs[:-1] + CODES[2:]
if split:
    refs += ("MS", "T4", "H") if hybrid else ("MS", "TS", "VS")
if low:
    refs += ("TL", "VL")
signals = defaultdict(set)
lines = defaultdict(Counter)
raw = gzip.decompress((root / "runs.csv.gz").read_bytes())
check(digest(raw) == meta["csv_sha256"], "CSV")
packed = b"".join(bytes.fromhex(train["tables"][k]) for k in CODES)
check(digest(packed) == meta["tables_sha256"] == train["tables_sha256"], "tables")
for k, code in enumerate(CODES):
    for i, (neg, pos) in enumerate(train["counts"][code]):
        check(
            (packed[64 * k + i // 8] >> (i % 8)) & 1
            == int(3 * pos >= neg and neg + pos > 0),
            "threshold",
        )

traces = {}
for z in meta["tests"]:
    n, h, b, d = (z[k] for k in ("seed", "history", "dose", "delay"))
    path = root / f"{n}-{h}-{b}-{d}.bin"
    if path.exists():
        trace = path.read_bytes()
        check(digest(trace) == z["sha256"], "trace")
        traces[str(n), h + str(b), str(d)] = trace


def mask(indices):
    return f"{sum(1 << (i - 1) for i in indices):08x}"


def ratio(a, b):
    return "" if not b else f"{100 * a / b:.5f}"


names = ("M", "Z", "A", "F", "E") + CODES
counts = defaultdict(Counter)
paired = defaultdict(Counter)
seeds = defaultdict(set)
vectors = {
    (level, k): defaultdict(lambda: [0, 0, 0, 0])
    for level in ("full", "table")
    for k in CODES
}
unseen = defaultdict(set)
checked = 0
records = csv.reader(raw.decode().splitlines())
check(tuple(next(records)[22:-5]) == CODES, "index order")
with (root / "trials.csv").open("w", newline="") as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(["seed", "case", "d", "direction", "target", *names])
    for key, group in groupby(records, lambda row: tuple(row[:3])):
        seed, case, d = key
        targets = set()
        alarms = {k: set() for k in names}
        for i, r in enumerate(group, 1):
            check(i == int(r[3]), "order")
            flags, choices = map(int, r[4:6])
            now = bytes(map(int, r[6:13]))
            fs = list(map(int, r[22:-5]))
            n, j, u, v = (int(z) != 0 for z in r[-5:-1])
            label = int(n != j and u == j and v == n)
            check(label == int(r[-1]), "label")
            if key in traces:
                trace = traces[key]
                tick = len(trace) // 148 - 514 + int(d) + i
                off = 148 * (tick - 2)
                for lag in (0, 1):
                    check(
                        [trace[off - 148 * lag + k] for k in (0, 1, 2, 64, 3, 60, 4)]
                        == list(map(int, r[6 + 7 * lag : 13 + 7 * lag])),
                        "inputs",
                    )
                hist = []
                for idx in range(off - 8 * 148, off, 148):
                    w = trace[idx + 3]
                    hist.append((w * trace[idx + 60] + (64 - w) * trace[idx + 4]) // 64)
                check(
                    [trace[off + 56], trace[off + 8]] == list(map(int, r[20:22])),
                    "second ring",
                )
                check(
                    fs == features(now, hist, trace[off + 56], trace[off + 8], CODES),
                    "SM83 features",
                )
                checked += 1
            if label:
                targets.add(i)
            for k, bit in zip(names, (0, 1, 2, 3, 6)):
                if flags & (1 << bit):
                    alarms[k].add(i)
            for ix, (code, f) in enumerate(zip(CODES, fs)):
                candidate = bool(flags & 8)
                cell = f + (0 if flags & 1 else 256)
                if candidate and (
                    (low and code in ("TS", "VS", "TL", "VL", "T4", "H"))
                    or (series and ix >= 2)
                ):
                    signals[code, cell].add(fs[4 if code.startswith("V") else 1])
                    if case == "S16":
                        hit = (choices >> ix) & 1
                        lines[code, "M" if flags & 1 else "D"].update(
                            targets=label,
                            TP=hit * label,
                            FP=hit * (1 - label),
                            observations=1,
                        )
                if choices & (1 << ix):
                    alarms[code].add(i)
                for level, value in (("full", now + bytes([f])), ("table", cell)):
                    if level == "table" and not candidate:
                        continue
                    a = vectors[level, code][value]
                    a[label] += 1
                    a[2 + label] += case == "C14"
                if candidate and sum(train["counts"][code][cell]) == 0:
                    unseen[code].add(cell)
        check(i == 32, "trajectory")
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
                    for ref in refs:
                        gained = a - alarms[ref]
                        lost = alarms[ref] - a
                        paired[sub, name, ref].update(
                            TP_added=len(gained & targets),
                            TP_lost=len(lost & targets),
                            FP_added=len(gained - targets),
                            FP_removed=len(lost - targets),
                            new_negative=int(
                                not targets and bool(a) and not alarms[ref]
                            ),
                            spared_negative=int(
                                not targets and not a and bool(alarms[ref])
                            ),
                        )
check(checked == 32 * len(traces) and counts["all", "M"]["trials"] == 10240, "coverage")
print(len(traces), sum(z["ticks"] for z in meta["tests"]), checked)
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
    writer.writerow(["group", "rule", "reference", *paired["all", "B", "T1"].keys()])
    for key, c in sorted(paired.items()):
        writer.writerow([*key, *c.values()])
with (
    (root / "conflicts.csv").open("w", newline="") as file,
    (root / "ambiguity.csv").open("w", newline="") as stats,
):
    writer = csv.writer(file, lineterminator="\n")
    summary = csv.writer(stats, lineterminator="\n")
    writer.writerow("level code state negatives positives C14_neg C14_pos".split())
    summary.writerow(
        "level code states mixed positives negatives min_errors C14_neg_mixed C14_pos_mixed C14_total unseen_cells unseen_obs unseen_positive".split()
    )
    for (level, k), states in vectors.items():
        mixed = [(state, c) for state, c in states.items() if c[1] and c[0]]
        new = unseen[k] if level == "table" else set()
        summary.writerow(
            [
                level,
                k,
                len(states),
                len(mixed),
                sum(c[1] for state, c in mixed),
                sum(c[0] for state, c in mixed),
                sum(min(c[:2]) for state, c in mixed),
                sum(c[2] for state, c in mixed),
                sum(c[3] for state, c in mixed),
                sum(c[2] + c[3] for c in states.values()),
                len(new),
                sum(sum(states[i][:2]) for i in new),
                sum(states[i][1] for i in new),
            ]
        )
        for state, c in mixed:
            writer.writerow(
                [level, k, " ".join(map(str, state)) if level == "full" else state, *c]
            )
if low or series:
    with (root / "signals.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(
            ["code", "cell", "values", "span_ge_32", "mixed", "negatives", "positives"]
        )
        for (code, cell), values in sorted(signals.items()):
            neg, pos = vectors["table", code][cell][:2]
            writer.writerow(
                [
                    code,
                    cell,
                    " ".join(map(str, sorted(values))),
                    int(max(values) - min(values) >= 32),
                    int(bool(neg and pos)),
                    neg,
                    pos,
                ]
            )
    with (root / "s16.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["code", "line", "targets", "TP", "FP", "observations"])
        for key, row in sorted(lines.items()):
            writer.writerow([*key, *row.values()])

if hybrid:
    children = vectors["table", "H"]
    with (root / "partition.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow("T4 neg0 pos0 neg1 pos1 divided mixed purified".split())
        for cell, parent in sorted(vectors["table", "T4"].items()):
            a, b = (children.get(cell + offset, [0] * 4) for offset in (0, 16))
            check(
                not cell & 16 and [x + y for x, y in zip(a, b)] == parent,
                "spatial partition",
            )
            mixed = all(parent[:2])
            divided = any(a[:2]) and any(b[:2])
            pure = mixed and not all(a[:2]) and not all(b[:2])
            writer.writerow([cell, *a[:2], *b[:2], int(divided), int(mixed), int(pure)])

if series:
    from calibration_sizes import compare_sizes

    compare_sizes(root, train, vectors, paired)
elif split:

    def minimum(code):
        return sum(min(c[:2]) for c in vectors["full", code].values())

    pairs = [("B", "MS"), ("T1", "TS"), ("V1", "VS")]
    if hybrid:
        pairs = [("B", "MS"), ("TL", "T4"), ("H", "T4")]
    if low:
        pairs += [("T1", "TL"), ("V1", "VL")]
    for source, reduced in pairs:
        check(minimum(source) <= minimum(reduced), "coarsening")
else:
    check(
        sorted(vectors["full", "T1"].values())
        == sorted(vectors["full", "T2"].values()),
        "bijection",
    )
