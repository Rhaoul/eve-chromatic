"""Audit all transitions and distinguish pairwise from group separation."""

import json
import lzma
import sys
from collections import Counter
from itertools import product
from pathlib import Path
from p4_d11 import SOURCE, SIZE, LIVE, cohort, check, digest
from p4_203 import transition
from cell_stability_summary import save

CUT = 272
END = 773
LOCAL = ("signal", "energy", "charge", "weight", "pool")
FIELDS = (
    "left",
    "right",
    "stimulus",
    "diffusion",
    "drive",
    *LOCAL,
    "uptake",
    "basal",
    "available",
    "activity",
)


def audit(buf, case):
    death, archive, t, cut = case
    rows = [buf[k : k + 180] for k in range(0, SIZE, 180)]
    check(rows[260 + t][:148] == cut, "quiet cut")
    check(
        b"".join(
            rows[i][:3] + rows[i][64:65] + rows[i + 1][164:165] for i in range(260, 772)
        )
        + rows[-1][:3]
        == archive,
        "historical trajectory",
    )
    check(
        next((j for j, r in enumerate(rows[261:], 1) if r[0] == r[2] == 0), 0) == death,
        "outcome",
    )
    result = []
    for i, row in enumerate(rows):
        if i:
            prev = rows[i - 1]
            item = transition(prev, row, 0, 0)
            for cell in range(1, 16):
                transition(prev, row, cell, 0)
        else:
            item = {k: None for k in FIELDS}
        item.update(
            rng=row[144:148],
            input8=row[156] if i else None,
            ring=row[:80],
            central=row[:4] + row[64:65],
            neighbors=(row[60], row[4]),
        )
        result.append(item)
    return result


def compare(a, b, x, y):
    info = dict(live=a, dead=b)
    for k in ("rng", "input8", "ring", "left", "right", "central"):
        info["absolute_" + k] = next(
            (i for i in range(END) if x[i][k] != y[i][k]), None
        )
    for k in ("central", "neighbors", "ring"):
        info["same12_" + k] = int(x[CUT][k] == y[CUT][k])
    for k in (*FIELDS, "central"):
        diff = [i - 260 for i in range(CUT + 1, END) if x[i][k] != y[i][k]]
        info["first_" + k] = diff[0] if diff else None
        info["persistent_" + k] = (
            max(set(diff) - {v + 1 for v in diff}) if diff and diff[-1] == 512 else None
        )
    t = info["first_central"]
    info["strict"] = int(
        bool(
            info["same12_central"]
            and t
            and t == info["first_signal"]
            and x[260 + t]["diffusion"] != y[260 + t]["diffusion"]
            and x[259 + t]["neighbors"] != y[259 + t]["neighbors"]
        )
    )
    info["coincident"] = " ".join(k for k in LOCAL if t and info["first_" + k] == t)
    return info


def analyze(root, out):
    cases = cohort()
    meta = json.loads((root / "parity.json").read_text())
    raw = lzma.decompress((root / "runs.bin.xz").read_bytes())
    check(
        meta["source"] == SOURCE
        and meta["seeds"] == list(cases)
        and digest(raw) == meta["sha256"]
        and len(raw) == SIZE * len(cases),
        "archive",
    )
    runs = {
        n: audit(raw[j * SIZE : (j + 1) * SIZE], case)
        for j, (n, case) in enumerate(cases.items())
    }
    dead = [n for n in cases if n not in LIVE]
    pairs = [compare(a, b, runs[a], runs[b]) for a, b in product(LIVE, dead)]
    summary = []
    distributions = []
    for k in FIELDS:
        apart = []
        for i in range(CUT, END):
            a, b = [Counter(runs[n][i][k] for n in subset) for subset in (LIVE, dead)]
            if i > CUT and a.keys().isdisjoint(b):
                apart.append(i - 260)
            if i <= 283:
                for v in sorted(a.keys() | b.keys(), key=str):
                    distributions.append(
                        dict(
                            tick=i - 260,
                            field=k,
                            value="NA" if v is None else v,
                            live=a[v],
                            dead=b[v],
                        )
                    )
        summary.append(
            dict(
                field=k,
                first_disjoint=apart[0] if apart else None,
                ticks_disjoint=len(apart),
                disjoint512=int(512 in apart),
            )
        )
    out.mkdir(parents=True, exist_ok=True)
    save(out, "pairs.csv", pairs)
    save(out, "separation.csv", summary)
    save(out, "distributions.csv", distributions)


if __name__ == "__main__":
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
