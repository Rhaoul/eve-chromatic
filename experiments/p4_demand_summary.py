"""Audit demand against actual uptake and attribute unmet units."""

import csv
import json
import lzma
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from p4_demand import SEEDS, check, digest

CATEGORIES = (
    "silent",
    "full",
    "pool_partial",
    "pool_zero",
    "room_partial",
    "room_zero",
    "tie_partial",
    "tie_zero",
)


def classify(x, e, r, u):
    d = min(12, 4 + x // 16) if x else 0
    c = 255 - e
    check(u == min(d, r, c), "uptake")
    if not d:
        return "silent", d
    if u == d:
        return "full", d
    cause = "pool" if r < c else "room" if c < r else "tie"
    return cause + ("_partial" if u else "_zero"), d


def test():
    examples = [
        (0, 4, 4),
        (1, 4, 4),
        (1, 2, 4),
        (1, 0, 4),
        (1, 4, 2),
        (1, 4, 0),
        (1, 2, 2),
        (1, 0, 0),
    ]
    for label, (x, r, c) in zip(CATEGORIES, examples, strict=True):
        check(
            classify(x, 255 - c, r, min(4 if x else 0, r, c))[0] == label,
            "classification",
        )
    check(classify(255, 0, 64, 12) == ("full", 12), "cap")


def windows(d, death):
    if not d:
        return [("prep", 0, 260)]
    result = [("early", 0, 23), ("late", 23, 512)]
    if death:
        result.extend(
            [
                ("before", 0, death - 1),
                ("death", death - 1, death),
                ("after", death, 512),
                ("last4", max(0, death - 4), death),
            ]
        )
    return result


def analyze(root, out):
    test()
    raw = lzma.decompress((root / "scan.txt.xz").read_bytes())
    check(
        digest(raw) == json.loads((root / "parity.json").read_text())["sha256"],
        "archive",
    )
    grid = product(SEEDS, range(33))
    totals = defaultdict(Counter)
    exploratory = Counter()
    stops = []
    for line in raw.splitlines():
        if line.startswith(b"T,"):
            continue
        tag, n, d, death, h = line.split(b",")
        n, d, death = map(int, (n, d, death))
        buf = bytes.fromhex(h.decode())
        length = 512 if d else 260
        check(
            tag == b"L" and next(grid) == (n, d) and len(buf) == length * 12, "layout"
        )
        group = "prep" if not d else "dead" if death else "alive"
        if death:
            pools = buf[2::12]
            exploratory["full_pool_last4"] += (
                pools[death - 4 : death] == bytes([64]) * 4
            )
        elif d:
            signals = buf[0::12]
            exploratory["alive_silent_run_by23"] += bytes(4) in signals[:23]
            exploratory["alive_silent_20_23"] += signals[19:23] == bytes(4)
        for k in range(4):
            check(buf[4 + k :: 12] == buf[8 + k :: 12], "mirror")
        if death:
            x, e, r, u = buf[12 * (death - 1) : 12 * (death - 1) + 4]
            stops.append([n, d, death, x, e, r, 255 - e, u])
        for j, i in enumerate((0, 1, 15)):
            rows = list(zip(*(buf[4 * j + k :: 12] for k in range(4)), strict=True))
            for window, start, end in windows(d, death):
                totals[window, group, i].update(rows[start:end])
    check(next(grid, None) is None, "coverage")
    out.mkdir(parents=True, exist_ok=True)
    (out / "exploratory.json").write_text(json.dumps(exploratory, indent=2) + "\n")
    with (out / "extinctions.csv").open("w", newline="") as fp:
        w = csv.writer(fp, lineterminator="\n")
        w.writerow(
            ["seed", "delay", "death", "signal", "energy", "pool", "room", "uptake"]
        )
        w.writerows(stops)
    with (out / "summary.csv").open("w", newline="") as fp:
        w = csv.writer(fp, lineterminator="\n")
        w.writerow(
            [
                "window",
                "group",
                "cell",
                "ticks",
                *CATEGORIES,
                "silent_ready",
                "both_below",
                "demand",
                "uptake",
                "pool_loss",
                "room_loss",
                "tie_loss",
            ]
        )
        for key, counts in sorted(totals.items()):
            stats = Counter()
            for (x, e, r, u), num in counts.items():
                label, d = classify(x, e, r, u)
                stats[label] += num
                stats["silent_ready"] += num * (not x and min(r, 255 - e) >= 4)
                stats["both_below"] += num * (max(r, 255 - e) < d)
                stats["demand"] += num * d
                stats["uptake"] += num * u
                if d > u:
                    stats[label.split("_")[0] + "_loss"] += num * (d - u)
            fields = (
                *CATEGORIES,
                "silent_ready",
                "both_below",
                "demand",
                "uptake",
                "pool_loss",
                "room_loss",
                "tie_loss",
            )
            check(
                sum(stats[k] for k in fields[-3:]) == stats["demand"] - stats["uptake"],
                "loss",
            )
            w.writerow([*key, sum(counts.values()), *[stats[k] for k in fields]])


if __name__ == "__main__":
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
