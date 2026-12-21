"""Aggregate only a completed paired extinction campaign."""

import csv
import gzip
import hashlib
import json
import sys
from pathlib import Path
from statistics import median

root = Path(sys.argv[1])
meta = json.loads((root / "parity.json").read_text())
raw = gzip.decompress((root / "runs.csv.gz").read_bytes())
if hashlib.sha256(raw).hexdigest() != meta["csv_sha256"]:
    raise ValueError("CSV mismatch")
rows = {}
for row in csv.DictReader(raw.decode().splitlines()):
    key = row.pop("h"), row.pop("pattern"), int(row.pop("dose")), int(row.pop("seed"))
    if key in rows:
        raise ValueError(key)
    rows[key] = {k: int(v) for k, v in row.items()}
seeds = range(731001, 731065)
patterns = ["M", "1/1", "4/4", "12/12", "4/12"]


def run(h, k, d, s):
    return rows[h, k if d else "M", d, s]


def dead(h, k, d, s):
    return int(bool(run(h, k, d, s)["dead512"]))


def span(x):
    return [min(x), median(x), max(x)] if x else []


def count(rs, fn):
    return sum(bool(fn(r)) for r in rs)


if len(rows) != 123136:
    raise ValueError("size")
for (h, k, d, s), r in rows.items():
    ref = run(h, "M", 0, s)
    if any(r[field] != ref[field] for field in ("x", "q", "e", "pool", "prior")):
        raise ValueError(("unpaired", h, k, d, s))
    on, off = (96, 0) if k == "M" else map(int, k.split("/"))
    if r["last"] != d + max(0, (d - 1) // on) * off:
        raise ValueError(("schedule", h, k, d, s))
    if r["dead512"] != (r["dead544"] if r["dead544"] <= 512 else 0):
        raise ValueError(("horizon", h, k, d, s))
    if r["dead544"] and not all(0 < r[f] <= r["dead544"] for f in ("x0", "e0")):
        raise ValueError(("zero", h, k, d, s))
print("ticks", sum(t["ticks"] for t in meta["tests"]))
for h in "CSPR":
    start = [run(h, "M", 0, s) for s in seeds]
    print(h, {v: span([r[v] for r in start]) for v in ("x", "q", "e", "pool")})
for group in ("zero", "all"):
    rs = [r for (h, k, d, s), r in rows.items() if (not d) == (group == "zero")]
    print(
        group,
        len(rs),
        {
            v: count(rs, lambda r: r[v])
            for v in ("prior", "e0", "x0", "dead512", "dead544", "others")
        },
    )
    print(
        "e0 alive",
        count(rs, lambda r: 0 < r["e0"] <= 512 and not r["dead512"]),
        "x0 alive",
        count(rs, lambda r: 0 < r["x0"] <= 512 and not r["dead512"]),
        "probe higher (dead,alive)",
        [
            count(rs, lambda r: bool(r["dead512"]) == b and r["probe"] > r["control"])
            for b in (True, False)
        ],
    )
with (root / "doses.csv").open("w", newline="") as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(
        "history pattern dose dead before_or_at_last after_last e0_alive probe_higher_alive saved_vs_M lost_vs_M saved_vs_S lost_vs_S".split()
    )
    for h in "CSPR":
        for k in patterns:
            totals = []
            for d in range(97):
                rs = [run(h, k, d, s) for s in seeds]
                pairs = [
                    sum(dead(ref, p, d, s) - dead(h, k, d, s) == sign for s in seeds)
                    for ref, p in [(h, "M"), ("S", k)]
                    for sign in [1, -1]
                ]
                totals.append(count(rs, lambda r: r["dead512"]))
                writer.writerow(
                    [
                        h,
                        k,
                        d,
                        totals[-1],
                        count(rs, lambda r: 0 < r["dead512"] <= r["last"]),
                        count(rs, lambda r: r["dead512"] > r["last"]),
                        count(rs, lambda r: 0 < r["e0"] <= 512 and not r["dead512"]),
                        count(
                            rs, lambda r: not r["dead512"] and r["probe"] > r["control"]
                        ),
                        *pairs,
                    ]
                )
            first = [
                next((d for d in range(97) if dead(h, k, d, s)), None) for s in seeds
            ]
            reversals = sum(
                dead(h, k, d - 1, s) > dead(h, k, d, s)
                for d in range(1, 97)
                for s in seeds
            )
            print(
                h,
                k,
                span([x for x in first if x is not None]),
                "censored",
                first.count(None),
                "rev",
                reversals,
                [totals[d] for d in (24, 48, 56, 96)],
                "sum",
                sum(totals),
            )
