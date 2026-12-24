"""Audit the post-14 sweep, compare archived controls and score survival."""

import json
import lzma
import sys
from pathlib import Path
from collections import Counter
from cell_stability_summary import save
from p4_d11_energy import (
    ARMS as ENDPOINTS,
    SOURCE,
    WIDTH,
    backgrounds,
    natural,
    check,
    digest,
)
from p4_d11_energy_summary import audit, compare
from p4_d11_threshold import ARMS

CONTROL = "9cb61af7638593a4e3d2cd9f8cd200905773ae9e7b7ea0f6f8526e2a8406ae3d"


def read(root, seeds, arms):
    meta = json.loads((root / "parity.json").read_text())
    raw = lzma.decompress((root / "runs.bin.xz").read_bytes())
    check(
        meta["source"] == SOURCE
        and meta["seeds"] == seeds
        and list(map(tuple, meta["arms"])) == arms
        and digest(raw) == meta["sha256"]
        and len(raw) == len(seeds) * len(arms) * WIDTH,
        "layout",
    )
    return raw


def analyze(root, out):
    seeds = list(natural())
    states = backgrounds(seeds)
    control = read(Path("docs/reports/data/p4_d11_energy"), seeds, ENDPOINTS)
    check(digest(control) == CONTROL, "historical endpoints")
    raw = read(root, seeds, ARMS)
    outcomes, ticks, pairs, profiles = [], [], [], []
    for idx, n in enumerate(seeds):
        traces = {}
        result = {}
        for base, e in ARMS:
            pre, _ = states[n, base]
            off = len(outcomes) * WIDTH
            buf = traces[base, e] = raw[off : off + WIDTH]
            if (base, e) in ENDPOINTS:
                start = (idx * len(ENDPOINTS) + ENDPOINTS.index((base, e))) * WIDTH
                check(control[start : start + WIDTH] == buf, "historical trajectory")
            row = result[base, e] = audit(n, base, e, buf, pre, ticks)
            row["signal23"] = buf[(23 - 15) * 180]
            row["immediate"] = int(
                (row["signal23"] > 0 and row["first_uptake"] == 24)
                if e > 18
                else row["death"] == 23
            )
            row["strict"] = int(
                row["immediate"]
                and not row["revival"]
                and row["death"] == (23 if e == 18 else 0)
            )
            outcomes.append(row)
        for e in range(18, 23):
            pair = compare(n, e, traces[33, e], traces[34, e])
            a, b = [result[k, e]["death"] for k in (33, 34)]
            pair.update(
                date_difference=int(a != b), outcome_difference=int(bool(a) != bool(b))
            )
            pairs.append(pair)
        for base in (33, 34):
            rows = [result[base, e] for e in range(18, 23)]
            survived = [not r["death"] for r in rows]
            profiles.append(
                dict(
                    seed=n,
                    base=base,
                    minimum=next((r["energy14"] for r in rows if not r["death"]), 0),
                    monotone=int(survived == sorted(survived)),
                    strict=int(all(r["strict"] for r in rows)),
                    **{f"death{r['energy14']}": r["death"] for r in rows},
                )
            )
    print(Counter((r["minimum"], r["monotone"], r["strict"]) for r in profiles))
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in [
        ("outcomes", outcomes),
        ("ticks", ticks),
        ("pairs", pairs),
        ("profiles", profiles),
    ]:
        save(out, name + ".csv", rows)


if __name__ == "__main__":
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
