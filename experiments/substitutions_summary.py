"""Summarise death times as paired, same-start switches. Bit 0 means start 1."""

from collections import Counter, defaultdict
import csv
import gzip
import hashlib
from itertools import groupby
import json
from pathlib import Path
import sys

out = Path(sys.argv[1])
meta = json.loads((out / "parity.json").read_text())
raw = gzip.decompress((out / "runs.csv.gz").read_bytes())
if hashlib.sha256(raw).hexdigest() != meta["csv_sha256"]:
    raise ValueError("CSV mismatch")
print(len(meta["tests"]), sum(t["ticks"] for t in meta["tests"]))
lengths = (1, 2, 4, 8)
pairs = {}
for key, group in groupby(
    csv.reader(raw.decode().splitlines()[1:]), lambda r: tuple(r[:3])
):
    bits = {}
    for length in lengths:
        u = v = 0
        for s in range(1, 33):
            _, _, _, size, start, base, n, j, a, b = next(group)
            if int(size) != length or int(start) != s:
                raise ValueError("order")
            n, j, a, b = map(int, (n, j, a, b))
            if bool(a) != bool(n):
                u |= 1 << (s - 1)
            if bool(b) != bool(j):
                v |= 1 << (s - 1)
        bits[length] = (u, v)
    if next(group, None) or key in pairs:
        raise ValueError("duplicate")
    pairs[key] = (int(base), n, j, bits)
if len(pairs) != 10240:
    raise ValueError("size")
survivors = defaultdict(set)
for (seed, case, d), (base, n, j, bits) in pairs.items():
    if base and not n:
        survivors[seed, case].add(int(d))
counts = defaultdict(Counter)
seeds = defaultdict(set)
hit_seeds = defaultdict(set)
starts = defaultdict(Counter)
with (out / "pairs.csv").open("w", newline="") as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(
        [
            "seed",
            "case",
            "d",
            "N",
            "J",
            "hole",
            "minimum",
            *[f"{a}{length}" for length in lengths for a in "UV"],
        ]
    )
    for (seed, case, d), (base, n, j, bits) in pairs.items():
        group = ("X" if n else "A") + ("X" if j else "A")
        ds = survivors[seed, case]
        hole = bool(base and n and ds and min(ds) < int(d) < max(ds))
        minimum = next(
            (length for length in lengths if bits[length][0] & bits[length][1]), 0
        )
        writer.writerow(
            [
                seed,
                case,
                d,
                n,
                j,
                int(hole),
                minimum,
                *[f"{v:08x}" for uv in bits.values() for v in uv],
            ]
        )
        for label in [group, group + "_hole"] if hole else [group]:
            for length, (u, v) in bits.items():
                key = case, label, length
                c = counts[key]
                seeds[key].add(seed)
                both = u & v
                if both:
                    hit_seeds[key].add(seed)
                c.update(
                    pairs=1,
                    U=int(bool(u)),
                    V=int(bool(v)),
                    both=int(bool(u and v)),
                    same=int(bool(both)),
                    neither=int(not (u or v)),
                    no_same=int(not both),
                    U_starts=u.bit_count(),
                    V_starts=v.bit_count(),
                    same_starts=both.bit_count(),
                    shortest=int(minimum == length),
                    never=int(minimum == 0),
                )
                for s in range(1, 33):
                    if both & (1 << (s - 1)):
                        starts[key][s] += 1
                if length > 1:
                    a, b = bits[length // 2]
                    c.update(
                        lost_U=(a & ~u).bit_count(),
                        lost_V=(b & ~v).bit_count(),
                        lost_same=(a & b & ~both).bit_count(),
                        lost_pairs=int(bool(a & b) and not both),
                    )
fields = "pairs U V both same neither no_same U_starts V_starts same_starts shortest never lost_U lost_V lost_same lost_pairs".split()
with (
    (out / "summary.csv").open("w", newline="") as file,
    (out / "starts.csv").open("w", newline="") as chart,
):
    writer = csv.writer(file, lineterminator="\n")
    grid = csv.writer(chart, lineterminator="\n")
    writer.writerow(["case", "group", "length", "seeds", "hit_seeds", *fields])
    grid.writerow(["case", "group", "length", *range(1, 33)])
    for key, c in sorted(counts.items()):
        writer.writerow(
            [*key, len(seeds[key]), len(hit_seeds[key]), *[c[f] for f in fields]]
        )
        grid.writerow([*key, *[starts[key][s] for s in range(1, 33)]])
        if key[2] == 1:
            print(
                key[:2],
                c["pairs"],
                "min",
                *[counts[key[:2] + (length,)]["shortest"] for length in lengths],
                "never",
                c["never"],
            )
