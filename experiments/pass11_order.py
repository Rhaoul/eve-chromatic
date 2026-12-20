"""PASS 11: paired reversals at equal count, interval multiset and mean age."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from itertools import accumulate, combinations
from pathlib import Path

from pass11 import N, check, verify, write
from pass11_position import measure, span, summarize
from pass11_rare import START, gain
from pass11_recency import paired_block

RANKS = dict(A=(2, 10, 12), B=(4, 6, 14), C=(3, 10, 11), D=(5, 6, 13), E=(2, 8, 14), F=(7, 8, 9))
SS = dict(A=90880, B=90880, C=103040, D=103040, E=79360, F=133760)


def dates(arm):
    return list(accumulate((48 if j in RANKS[arm] else 8 for j in range(1, 16)), initial=192))


def schedule(arm):
    tape = bytearray(N - START)
    for t in dates(arm) + list(range(944, 1185, 16)):
        tape[t - START - 1] = 1
    return bytes(tape)


def check_schedules():
    check(len(set(map(schedule, RANKS))) == 6, "duplicate schedule")
    for a, b in ("AB", "CD", "EE", "FF"):
        x, y = dates(a), dates(b)
        check(x == [624 - t for t in reversed(y)], "reflection")
        check(
            sorted(j - i for i, j in combinations(x, 2))
            == sorted(j - i for i, j in combinations(y, 2)),
            "pair distances",
        )


def inspect(folder, row, arm, tape):
    gaps = [7] * 12 + [15] * 15 + [47] * 3 + [511]
    data, carry = measure(folder, row, 16, tape, gaps)
    em = bytes(x & 1 for x in data[132::148])
    pre = [t for t in range(177, 433) if em[t - 1]]
    intervals = [b - a for a, b in zip(pre, pre[1:])]
    check(tuple(i + 1 for i, v in enumerate(intervals) if v == 48) == RANKS[arm], "long ranks")
    check(intervals.count(8) == 12 and pre[:2] == [192, 200] and pre[-2:] == [424, 432], "timing")
    check(sum(pre) == 4992 and sum((t - 312) ** 2 for t in pre) == SS[arm], "moments")
    check(em[432:943] == bytes(511) and em[943:] == (b"\1" + bytes(15)) * 16 + b"\0", "tail")
    y = data[133::148]
    check(sum(y[179:432]) == 15 and y[432:943] == bytes(2) + b"\1" + bytes(508), "copies")
    check(sum(y[943:]) == 16, "tail copies")
    row.update(
        date_sum=sum(pre),
        age_sum=sum(432 - t for t in pre),
        ss=SS[arm],
        gain435=gain(data[434 * 148 : 435 * 148], 3),
    )
    return data, carry


def block(job):
    return paired_block(job, [(a, a) for a in RANKS], schedule, inspect)


def report(groups):
    results = {}
    arms = {}
    for i, name in enumerate(("BA", "DC", "FE")):
        pair = [g[i * 2 : i * 2 + 2] for g in groups]
        stats = summarize(pair, name[::-1])
        arms.update(stats["positions"])
        results[name] = dict(held=stats["primary"], recovery=stats["recovery"])
        if name == "BA":
            results["primary_verdict"] = stats["verdict"]
    for i, arm in enumerate(RANKS):
        arms[arm]["gain435"] = span([g[i]["gain435"] for g in groups])
    results.update(arms=arms, historical_failures=sum(r["audio_fail"] for g in groups for r in g))
    return results


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    verify()
    check_schedules()
    args.out.mkdir(parents=True)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        blocks = list(pool.map(block, [(args.out, s) for s in range(81001, 81025)]))
    verify()
    rows = [r for group, _ in blocks for r in group]
    errors = [e for _, fail in blocks for e in fail]
    if rows:
        with (args.out / "order.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    if errors or len(rows) != 144:
        write(args.out / "errors.json", errors)
        raise SystemExit("Incomplete: see errors.json")
    results = report([g for g, _ in blocks])
    write(args.out / "order.json", results)
    print(results)


if __name__ == "__main__":
    main()
