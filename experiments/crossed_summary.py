"""Crossed evaluation from archived measurements. No calibration step."""

import csv
import gzip
import json
import lzma
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from itertools import groupby
from pathlib import Path

from cell_stability_summary import metrics, pct, save, trace_check
from crossed import NAMES, SHA, archive
from time_space import CASES, check, digest

ALL = (1 << 32) - 1


def lot(args):
    root, lot_no = args
    first = 754001 + 64 * (lot_no - 1)
    base = root / f"{lot_no:02d}"
    out = root / "analysis"
    frozen = archive()
    masks = [0] * 1024
    for k in range(32):
        for i in range(512):
            if frozen[64 * k + i // 8] & (1 << (i % 8)):
                masks[512 * (k % 2) + i] |= 1 << k
    packed = out / f"{lot_no:02d}.csv.xz"
    if (base / "runs.csv.gz").exists():
        data = gzip.decompress((base / "runs.csv.gz").read_bytes())
        meta = json.loads((base / "parity.json").read_text())
        packed.write_bytes(lzma.compress(data, preset=1))
        check(lzma.decompress(packed.read_bytes()) == data, "archive")
    else:
        data = lzma.decompress(packed.read_bytes())
        meta = json.loads((out / "parity.json").read_text())[lot_no - 1]
    check(meta["tables_sha256"] == SHA and meta["csv_sha256"] == digest(data), "inputs")
    traces = {}
    for z in meta["tests"]:
        n, h, b, d = (z[k] for k in ("seed", "history", "dose", "delay"))
        path = base / f"{n}-{h}-{b}-{d}.bin"
        if path.exists():
            trace = path.read_bytes()
            check(digest(trace) == z["sha256"], "snapshot")
            traces[n, h + str(b), d] = trace
    expected = 44 if lot_no == 1 else 1
    check(
        len(meta["tests"]) == expected and len(traces) in (0, expected), "trace count"
    )
    rows = csv.reader(data.decode().splitlines())
    check(
        next(rows)[22:] == ["B", "T1", "TL", "H", "N", "J", "U", "V", "target"],
        "columns",
    )
    trials = []
    vectors = [[Counter(), Counter()] for _ in range(2)]
    negatives = Counter()
    misses = []
    positives = Counter()
    common_fp = Counter()
    hits = Counter()
    checked = 0
    fp_union = fp_common = tick_union = tick_common = 0
    for key, group in groupby(rows, lambda r: (int(r[0]), r[1], int(r[2]))):
        seed, case, d = key
        trial = dict.fromkeys(NAMES, 0)
        trial.update(seed=seed, case=case, d=d, E=0, target=0)
        union = 0
        common = (1 << 32) - 1
        for s, r in enumerate(group, 1):
            check(s == int(r[3]), "position")
            flags, choice = map(int, r[4:6])
            now = bytes(map(int, r[6:13]))
            c, t, tl, h = map(int, r[22:26])
            v = (int(r[20]) + int(r[21])) // 2
            n, j, u, w = (int(z) != 0 for z in r[26:30])
            y = int(n != j and u == j and w == n)
            check(y == int(r[-1]), "label")
            if key in traces:
                trace_check(traces[key], d, s, now, [c, t, tl, h])
                checked += 1
            offset = 0 if flags & 1 else 256
            expected = (
                (masks[tl + offset] | masks[512 + h + offset]) if flags & 8 else 0
            )
            check(choice == expected, "frozen masks")
            for k, value in enumerate((tl, h)):
                vectors[k][y][now + bytes([value])] += 1
            state = now + bytes([t, v])
            if y:
                positives[state] += 1
            if not y:
                negatives[state] += 1
                if case == "C14" and choice == ALL:
                    common_fp[state] += 1
            elif case == "S16":
                hits["none" if not choice else "all" if choice == ALL else "some"] += 1
                if not choice:
                    misses.append(
                        dict(
                            lot=lot_no,
                            seed=seed,
                            d=d,
                            s=s,
                            TL=tl + offset,
                            H=h + offset,
                            state=(now + bytes([t, v])).hex(),
                            candidate=int(bool(flags & 8)),
                        )
                    )
            bit = 1 << (s - 1)
            if y:
                trial["target"] |= bit
            if flags & 64:
                trial["E"] |= bit
            if choice:
                for k, name in enumerate(NAMES):
                    if choice & (1 << k):
                        trial[name] |= bit
        check(s == 32, "trajectory")
        trials.append(trial)
        if case == "C14" and not trial["target"]:
            for name in NAMES:
                union |= trial[name]
                common &= trial[name]
            fp_union += bool(union)
            fp_common += all(trial[name] for name in NAMES)
            tick_union += union.bit_count()
            tick_common += common.bit_count()
    check(checked == 32 * len(traces), "snapshot coverage")
    keys = [(r["seed"], r["case"], r["d"]) for r in trials]
    check(
        keys
        == [
            (n, h + str(b), d)
            for n in range(first, first + 64)
            for h, b in CASES
            for d in range(1, 33)
        ],
        "test grid",
    )
    errors = [sum((a & b).values()) for a, b in vectors]
    s16 = [r for r in trials if r["case"] == "S16"]
    c14 = [r for r in trials if r["case"] == "C14"]
    e = metrics(trials, "E")
    es = metrics(s16, "E")
    check(es["TP"] and e["TP"] and sum(hits.values()) == es["targets"], "reference")
    scores = []
    for k, name in enumerate(NAMES):
        a, b, f = (metrics(group, name) for group in (trials, s16, c14))
        i = (429, 461)[k % 2]
        scores.append(
            dict(
                lot=lot_no,
                table=name,
                rule=name[:-2],
                cell=i,
                on=(masks[512 * (k % 2) + i] >> k) & 1,
                targets=a["targets"],
                TP=a["TP"],
                FP=a["FP"],
                global_pct=a["recall_pct"],
                global_pass=int(10 * a["TP"] >= 9 * e["TP"]),
                S16_targets=b["targets"],
                S16_TP=b["TP"],
                S16_FP=b["FP"],
                S16_pct=b["recall_pct"],
                S16_pass=int(10 * b["TP"] >= 9 * es["TP"]),
                C14_FP=f["FP"],
                C14_alerted=f["negative_alerted"],
                C14_seeds=f["false_seeds"],
                min_errors=errors[k % 2],
            )
        )
    wins = sum(
        h["S16_pass"]
        and h["global_pass"]
        and h["C14_alerted"] < t["C14_alerted"]
        and errors[1] < errors[0]
        for t, h in zip(scores[::2], scores[1::2])
    )
    summary = dict(
        lot=lot_no,
        first=first,
        last=first + 63,
        E_TP=e["TP"],
        S16=es["targets"],
        E_S16=es["TP"],
        found_all=hits["all"],
        found_some=hits["some"],
        found_none=hits["none"],
        union_pass=int(10 * (hits["all"] + hits["some"]) >= 9 * es["TP"]),
        C14_negative=f["negative_trials"],
        C14_common=fp_common,
        C14_union=fp_union,
        C14_tick_common=tick_common,
        C14_tick_union=tick_union,
        H_wins=wins,
    )
    print("verified", lot_no, checked, flush=True)
    return meta, summary, scores, negatives, misses, positives, common_fp


def mean(values):
    return sum(values, Fraction()) / len(values)


def recall(row):
    return Fraction(row["S16_TP"], row["S16_targets"])


def describe(part, kind, key):
    values = list(map(recall, part))
    return dict(
        group=kind,
        key=key,
        n=len(part),
        S16_mean=pct(mean(values), 1),
        S16_pooled=pct(
            sum(x["S16_TP"] for x in part), sum(x["S16_targets"] for x in part)
        ),
        S16_min=pct(min(values), 1),
        S16_max=pct(max(values), 1),
        S16_pass=sum(x["S16_pass"] for x in part),
        global_pass=sum(x["global_pass"] for x in part),
        C14_min=min(x["C14_alerted"] for x in part),
        C14_max=max(x["C14_alerted"] for x in part),
    )


def decompose(rule, part):
    grid = {(x["lot"], x["table"]): recall(x) for x in part}
    check(len(grid) == 256, "balanced")
    grand = mean(list(grid.values()))
    effects = []
    for axis in (0, 1):
        groups = {}
        for key, value in grid.items():
            groups.setdefault(key[axis], []).append(value)
        effects.append({k: mean(values) - grand for k, values in groups.items()})
    a, b = effects
    total = sum((x - grand) ** 2 for x in grid.values())
    lots = 16 * sum(x * x for x in a.values())
    tables = 16 * sum(x * x for x in b.values())
    residual = sum((x - grand - a[i] - b[j]) ** 2 for (i, j), x in grid.items())
    check(total == lots + tables + residual, "sum of squares")
    return dict(
        rule=rule,
        total_SS=str(total),
        lots_pct=pct(lots, total),
        tables_pct=pct(tables, total),
        interaction_pct=pct(residual, total),
    )


def main(root):
    out = root / "analysis"
    out.mkdir(exist_ok=True)
    parity = []
    lots = []
    scores = []
    negatives = Counter()
    misses = []
    positives = Counter()
    common_fp = Counter()
    with ProcessPoolExecutor(6) as pool:
        for meta, summary, rows, neg, miss, pos, fp in pool.map(
            lot, [(root, i) for i in range(1, 17)]
        ):
            parity.append(meta)
            lots.append(summary)
            scores.extend(rows)
            negatives.update(neg)
            misses.extend(miss)
            positives.update(pos)
            common_fp.update(fp)
    (out / "parity.json").write_text(json.dumps(parity) + "\n")
    save(out, "lots.csv", lots)
    save(out, "scores.csv", scores)
    local = Counter()
    for state, count in negatives.items():
        local[state[:7]] += count
    for r in misses:
        state = bytes.fromhex(r["state"])
        r.update(local_neg=local[state[:7]], raw_neg=negatives[state])
    if misses:
        save(out, "misses.csv", misses)
    # Exploratory mirror of the preregistered S16 collision analysis.
    by_local = Counter()
    for state, n in positives.items():
        by_local[state[:7]] += n
    if common_fp:
        save(
            out,
            "c14_exploratory.csv",
            [
                dict(
                    state=x.hex(), FP=n, local_pos=by_local[x[:7]], raw_pos=positives[x]
                )
                for x, n in sorted(common_fp.items())
            ],
        )
    groups = []
    decomposition = []
    for rule in ("TL", "H"):
        part = [x for x in scores if x["rule"] == rule]
        decomposition.append(decompose(rule, part))
        groups.append(describe(part, "family", rule))
        for kind in ("on", "table", "lot"):
            for value in sorted({x[kind] for x in part}):
                groups.append(
                    describe(
                        [x for x in part if x[kind] == value], kind, f"{rule}-{value}"
                    )
                )
    save(out, "groups.csv", groups)
    save(out, "decomposition.csv", decomposition)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
