"""Recheck the frozen decisions, then score each lot on identical observations."""

import csv
import gzip
import json
import sys
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path

from cell_stability import freeze
from time_space import STABLE_CODES, check, digest, features

WATCH = {"TL": 429, "H": 461}
CONTROLS = {"M": 1, "Z": 2, "A": 4, "F": 8, "E": 64}


def pct(x, n):
    return "" if not n else f"{100 * x / n:.5f}"


def save(root, name, rows):
    with (root / name).open("w", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def verify_inputs(root):
    train = json.loads((root / "calibration.json").read_text())
    rebuilt, packed = freeze(json.loads((root / "blocks.json").read_text()))
    meta = json.loads((root / "parity.json").read_text())
    check(
        train == rebuilt and list(train["tables"]) == list(rebuilt["tables"]),
        "blocks and frozen order",
    )
    check(digest(packed) == meta["tables_sha256"], "tables")
    raw = gzip.decompress((root / "runs.csv.gz").read_bytes())
    check(digest(raw) == meta["csv_sha256"], "test stream")
    traces = {}
    for z in meta["tests"]:
        n, h, b, d = (z[k] for k in ("seed", "history", "dose", "delay"))
        path = root / f"{n}-{h}-{b}-{d}.bin"
        if path.exists():
            trace = path.read_bytes()
            check(digest(trace) == z["sha256"], "trace")
            traces[n, h + str(b), d] = trace
    check(len(meta["tests"]) == 44 and len(traces) in (0, 44), "trace coverage")
    print(
        "traces", len(traces), "reference ticks", sum(z["ticks"] for z in meta["tests"])
    )
    return train["tables"], csv.DictReader(raw.decode().splitlines()), traces


def trace_check(trace, delay, s, now, fs):
    off = 148 * (len(trace) // 148 - 514 + delay + s - 2)
    check(bytes(trace[off + i] for i in (0, 1, 2, 64, 3, 60, 4)) == now, "local trace")
    prev = off - 148
    w = trace[prev + 3]
    t = (w * trace[prev + 60] + (64 - w) * trace[prev + 4]) // 64
    check(
        fs == features(now, [t], trace[off + 56], trace[off + 8], STABLE_CODES),
        "trace indices",
    )


def collect(root, tables, records, traces):
    # Reconstruct a 32-bit decision mask independently from the integer counts.
    active = defaultdict(int)
    for k, (name, tab) in enumerate(tables.items()):
        for i, (neg, pos) in enumerate(tab["counts"]):
            if pos and 3 * pos >= neg:
                active[name[:-2], i] |= 1 << k
    vectors = defaultdict(Counter)
    cells = defaultdict(Counter)
    trials = []
    checked = 0
    for key, group in groupby(
        records, lambda r: (int(r["seed"]), r["case"], int(r["d"]))
    ):
        seed, case, d = key
        alarms = dict.fromkeys([*CONTROLS, *tables], 0)
        targets = 0
        for s, r in enumerate(group, 1):
            check(int(r["s"]) == s, "order")
            n, j, u, v = (int(r[x]) != 0 for x in "NJUV")
            y = int(n != j and u == j and v == n)
            check(y == int(r["target"]), "label")
            bit = 1 << (s - 1)
            targets |= bit * y
            ctrl = int(r["controls"])
            for name, flag in CONTROLS.items():
                if ctrl & flag:
                    alarms[name] |= bit
            now = bytes(int(r[x]) for x in "xqerwgh")
            fs = [int(r[x]) for x in STABLE_CODES]
            if key in traces:
                trace_check(traces[key], d, s, now, fs)
                checked += 1
            choices = 0
            for code, index in zip(WATCH, fs[2:]):
                vectors[code, y][now + bytes([index])] += 1
                if ctrl & 8:
                    i = index + (0 if ctrl & 1 else 256)
                    cells[code, case, i][y] += 1
                    choices |= active[code, i]
            check(int(r["choices"]) == choices, "native mask")
            if choices:
                for k, name in enumerate(tables):
                    if choices & (1 << k):
                        alarms[name] |= bit
        check(s == 32, "trajectory")
        trials.append(dict(seed=seed, case=case, d=d, target=targets, **alarms))
    check(checked == 32 * len(traces) and len(trials) == 10240, "coverage")
    check({t["seed"] for t in trials} == set(range(753001, 753065)), "test seeds")
    save(root, "trials.csv", trials)
    cell_rows = []
    for (code, case, i), c in sorted(cells.items()):
        cell_rows.append(
            dict(rule=code, case=case, cell=i, negative=c[0], positive=c[1])
        )
    save(root, "cells.csv", cell_rows)
    errors = {
        code: sum((vectors[code, 0] & vectors[code, 1]).values()) for code in WATCH
    }
    return trials, cells, errors


def metrics(trials, name):
    tp = fp = targets = neg = alerted = 0
    seeds = set()
    for r in trials:
        y, a = r["target"], r[name]
        tp += (y & a).bit_count()
        fp += (a & ~y).bit_count()
        targets += y.bit_count()
        neg += not y
        alerted += int(not y and bool(a))
        if a & ~y:
            seeds.add(r["seed"])
    return dict(
        targets=targets,
        TP=tp,
        FN=targets - tp,
        FP=fp,
        TN=32 * len(trials) - targets - fp,
        recall_pct=pct(tp, targets),
        precision_pct=pct(tp, tp + fp),
        negative_trials=neg,
        negative_alerted=alerted,
        false_seeds=len(seeds),
    )


def summarize(root):
    tables, records, traces = verify_inputs(root)
    trials, cells, errors = collect(root, tables, records, traces)
    groups = {"all": trials}
    for case in sorted({r["case"] for r in trials}):
        groups[case] = [r for r in trials if r["case"] == case]
    stats = {
        (case, name): metrics(rows, name)
        for case, rows in groups.items()
        for name in (*CONTROLS, *tables)
    }
    save(
        root,
        "scores.csv",
        [dict(group=case, rule=name, **m) for (case, name), m in stats.items()],
    )
    check(
        stats["all", "E"]["TP"]
        and stats["S16", "E"]["TP"]
        and stats["C14", "E"]["negative_trials"],
        "denominators",
    )
    results = []
    for name, tab in tables.items():
        code = name[:-2]
        i = WATCH[code]
        neg, pos = tab["counts"][i]
        flag = int(pos > 0 and 4 * pos >= neg + pos)
        total = stats["all", name]
        s = stats["S16", name]
        c = stats["C14", name]
        focus = cells[code, "S16", i]
        row = dict(
            lot=int(name[-2:]),
            first=tab["first"],
            last=tab["last"],
            rule=code,
            cell=i,
            neg=neg,
            pos=pos,
            rate_pct=pct(pos, pos + neg),
            margin=3 * pos - neg,
            on=flag,
            full_min_errors=errors[code],
            TP=total["TP"],
            FP=total["FP"],
            global_pct=total["recall_pct"],
            global_pass=int(10 * total["TP"] >= 9 * stats["all", "E"]["TP"]),
            S16_TP=s["TP"],
            S16_FP=s["FP"],
            S16_pct=s["recall_pct"],
            S16_pass=int(10 * s["TP"] >= 9 * stats["S16", "E"]["TP"]),
            focus_TP=flag * focus[1],
            focus_FP=flag * focus[0],
            other_TP=s["TP"] - flag * focus[1],
            other_FP=s["FP"] - flag * focus[0],
            C14_FP=c["FP"],
            C14_alerted=c["negative_alerted"],
            C14_seeds=c["false_seeds"],
        )
        for line, start in (("M", 0), ("D", 256)):
            hits = Counter()
            for idx in range(start, start + 256):
                n, p = tab["counts"][idx]
                if p and 3 * p >= n:
                    hits.update(cells.get((code, "S16", idx), {}))
            row[line + "_TP"] = hits[1]
            row[line + "_FP"] = hits[0]
        for key in ("TP", "FP"):
            check(row["M_" + key] + row["D_" + key] == s[key], "line totals")
        results.append(row)
    save(root, "stability.csv", results)
    pairs = []
    for t, h in zip(results[::2], results[1::2]):
        check(
            t["lot"] == h["lot"] and t["rule"] == "TL" and h["rule"] == "H",
            "pair order",
        )
        pairs.append(
            dict(
                lot=t["lot"],
                TL=t["on"],
                H=h["on"],
                H_pass=int(
                    h["full_min_errors"] < t["full_min_errors"]
                    and h["C14_alerted"] < t["C14_alerted"]
                    and h["global_pass"]
                    and h["S16_pass"]
                ),
            )
        )
    save(root, "pairs.csv", pairs)
    summary = []
    for code in WATCH:
        for flag in ("all", 0, 1):
            part = [
                r for r in results if r["rule"] == code and flag in ("all", r["on"])
            ]
            if not part:
                continue
            row = dict(
                rule=code,
                condition=flag,
                lots=len(part),
                on=sum(r["on"] for r in part),
                S16_pass=sum(r["S16_pass"] for r in part),
                S16_mean_pct=pct(
                    sum(r["S16_TP"] for r in part),
                    len(part) * stats["S16", "E"]["targets"],
                ),
            )
            for key in (
                "S16_TP",
                "S16_FP",
                "other_TP",
                "other_FP",
                "C14_alerted",
                "margin",
            ):
                row[key + "_min"] = min(r[key] for r in part)
                row[key + "_max"] = max(r[key] for r in part)
            summary.append(row)
    save(root, "summary.csv", summary)
    print(
        "C14 distinct alert patterns",
        len({tuple(r[k] for r in groups["C14"]) for k in tables}),
    )


if __name__ == "__main__":
    summarize(Path(sys.argv[1]))
