"""Audit tickwise triplets and distinguish imposed from generated differences."""

import json
import lzma
import sys
from itertools import combinations
from pathlib import Path
from cell_stability_summary import save
from p4_203 import transition
from p4_d16 import SOURCE, SEEDS, ENERGIES, REF, WIDTH, SIZE, archived, check, digest

TICKS = range(17, 513)
FIELDS = (
    "available",
    "cap",
    "left",
    "right",
    "stimulus",
    "diffusion",
    "drive",
    "signal",
    "activity",
    "charge",
    "weight",
    "energy",
    "pool",
    "uptake",
    "basal",
    "positive",
    "absorbing",
    "external",
    "outside_energy",
)


def trace(n, e, pre, buf, expected, ticks):
    prev = bytearray(pre)
    prev[2] = e
    hist = {}
    first = take = death = revival = 0
    for t in TICKS:
        j = (t - 17) * 180
        row = buf[j : j + 180]
        item = transition(prev, row, 0, 0)
        for i in range(1, 16):
            transition(prev, row, i, 0)
        item.update(
            cap=min(255, 16 * item["available"] + 15) if item["available"] else 0,
            positive=int(row[0] > 0),
            absorbing=int(row[164] > 0),
        )
        ticks.append(dict(seed=n, energy16=e, tick=t, **item))
        item["external"] = row[4:64] + row[65:80]
        item["outside_energy"] = row[:2] + row[3:148]
        hist[t] = item
        if not first and row[0]:
            first = t
        if not take and row[164]:
            take = t
        if not death and row[0] == row[2] == 0:
            death = t
        if death and not revival and (row[0] or row[2]):
            revival = t
        prev = row
    check(
        [first, take, death, revival, *row[:4]] == expected[:4] + expected[6:],
        "historical events",
    )
    return hist


def analyze(root, out):
    old = archived()
    meta = json.loads((root / "parity.json").read_text())
    raw = lzma.decompress((root / "runs.bin.xz").read_bytes())
    check(
        meta["source"] == SOURCE
        and meta["seeds"] == SEEDS
        and digest(raw) == meta["sha256"]
        and len(raw) == SIZE * len(SEEDS),
        "archive",
    )
    ticks, pairs, triplets = [], [], []
    for idx, n in enumerate(SEEDS):
        b = raw[idx * SIZE : (idx + 1) * SIZE]
        pre = b[16 * 148 : 17 * 148]
        h = {}
        for k, e in enumerate(ENERGIES):
            j = REF + k * WIDTH
            h[e] = trace(n, e, pre, b[j : j + WIDTH], old[n, e], ticks)
        for a, z in combinations(ENERGIES, 2):
            for field in FIELDS:
                diff = [t for t in TICKS if h[a][t][field] != h[z][t][field]]
                same = next(
                    (
                        t
                        for t in TICKS
                        if diff and t > diff[0] and h[a][t][field] == h[z][t][field]
                    ),
                    0,
                )
                pairs.append(
                    dict(
                        seed=n,
                        a=a,
                        b=z,
                        field=field,
                        first=diff[0] if diff else 0,
                        first_return=same,
                        last=diff[-1] if diff else 0,
                        count=len(diff),
                    )
                )

        def values(t, k):
            return tuple(h[e][t][k] for e in ENERGIES)

        strict = (
            len(set(values(17, "drive"))) == 1
            and values(17, "drive")[0] > 63
            and values(17, "signal") == (31, 47, 63)
            and values(17, "activity") == (1, 2, 3)
            and values(17, "energy") == (0, 0, 0)
            and len(set(values(18, "uptake"))) == 3
        )
        info = dict(seed=n, strict=int(strict))
        for field in FIELDS[:-2]:
            seq = [(t, *values(t, field)) for t in TICKS]
            info["unique_" + field] = next(
                (t for t, a, m, z in seq if m != a and m != z), 0
            )
            info["isolated_" + field] = next(
                (t for t, a, m, z in seq if a == z and m != a), 0
            )
        for field in ("positive", "absorbing"):
            info["zero_only_" + field] = next(
                (t for t in TICKS if values(t, field) == (1, 0, 1)), 0
            )
        triplets.append(info)
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in [("ticks", ticks), ("pairs", pairs), ("triplets", triplets)]:
        save(out, name + ".csv", rows)


if __name__ == "__main__":
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
