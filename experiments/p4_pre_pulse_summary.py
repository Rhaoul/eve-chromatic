"""Recount pre-reception thresholds, adjacent cuts and no-pulse contrasts."""

import json
import lzma
import sys
from pathlib import Path
from itertools import product
from cell_stability_summary import save
from p4_pre_pulse import FIRST, check, digest

DELAYS = (0, *range(16, 33))


def minimum(values):
    return next((i for i, v in enumerate(values, 1) if v), 0)


def analyze(root, out):
    raw = lzma.decompress((root / "scan.txt.xz").read_bytes())
    check(
        digest(raw) == json.loads((root / "parity.json").read_text())["sha256"],
        "archive",
    )
    lines = iter(line for line in raw.splitlines() if not line.startswith(b"T,"))
    refs, cuts, pairs = [], [], []
    for n, d in product(range(FIRST, FIRST + 64), DELAYS):
        tag, seed, delay, stop, h = next(lines).split(b",")
        check(tag == b"N" and int(seed) == n and int(delay) == d, "reference order")
        stop = int(stop)
        b = bytes.fromhex(h.decode())
        check(len(b) == 2 * (d or 32), "window")
        if not d:
            control = {}
            physical = b
        check(b == physical[: len(b)], "physical prefix")
        previous = None
        count = intervals = 0
        for c in range(1, (d or 32) + 1):
            if b[2 * c - 2] or not b[2 * c - 1]:
                previous = None
                continue
            count += 1
            rows = []
            for e in range(1, 65):
                fields = next(lines).split(b",")
                check(
                    fields[0] == b"L"
                    and tuple(map(int, fields[1:5])) == (n, d, c, e)
                    and len(fields) == 15,
                    "grid",
                )
                rows.append(tuple(map(int, fields[5:])))
            f = rows[0][4]
            predicted = 2 * (f - c) + 1 if f else 0
            live = [not row[2] for row in rows]
            take = [bool(row[1]) for row in rows]
            m, u = minimum(live), minimum(take)
            if not d:
                control[c] = (f, m, live)
            f0, m0, baseline = control[c]
            valid = bool(predicted and predicted <= 64)
            cuts.append(
                dict(
                    seed=n,
                    delay=d,
                    cut=c,
                    at_press=int(c == d),
                    F=f,
                    F0=f0,
                    predicted=predicted,
                    minimum=m,
                    uptake_min=u,
                    control_min=m0,
                    F_error=int(bool(d and f0 and f != min(f0, d + 1))),
                    survival_error=int(valid and m > 0 and predicted != m),
                    uptake_error=int(valid and u > 0 and predicted != u),
                    contrast_error=int(
                        bool(
                            d
                            and m
                            and m0
                            and f0
                            and not (m < m0 if d + 1 < f0 else m == m0)
                        )
                    ),
                    nonmonotone=int(live != sorted(live)),
                    uptake_nonmonotone=int(take != sorted(take)),
                    survivors=sum(live),
                    gained=sum(a and not z for a, z in zip(live, baseline)),
                    lost=sum(z and not a for a, z in zip(live, baseline)),
                    transient=sum(bool(row[1] and row[2]) for row in rows),
                    revival=sum(bool(row[3]) for row in rows),
                    first_at_min=rows[m - 1][0] if m else 0,
                    take_at_min=rows[m - 1][1] if m else 0,
                )
            )
            if previous:
                intervals += 1
                last, old = previous
                dif = m - last if m and last else None
                aligned = sum(row[5] for row in old[2:])
                for a, z in zip(old[2:], rows[:-2], strict=True):
                    if a[5]:
                        check(a[:4] == z[:4] and a[6:] == z[6:], "identical future")
                pairs.append(
                    dict(
                        seed=n,
                        delay=d,
                        cut=c - 1,
                        previous=last,
                        minimum=m,
                        step=dif,
                        censored=int(dif is None),
                        failure=int(dif is not None and dif != -2),
                        aligned=aligned,
                        comparisons=62,
                        date_diff=sum(a[2] != z[2] for a, z in zip(old[2:], rows[:-2])),
                        outcome_diff=sum(
                            bool(a[2]) != bool(z[2]) for a, z in zip(old[2:], rows[:-2])
                        ),
                    )
                )
            previous = m, rows
        refs.append(
            dict(
                seed=n,
                delay=d,
                death=stop,
                before=int(bool(d and 0 < stop < d + 1)),
                at=int(bool(d and stop == d + 1)),
                after=int(bool(d and stop > d + 1)),
                alive=int(not stop),
                cuts=count,
                intervals=intervals,
                no_cut=int(not count),
                no_pair=int(not intervals),
            )
        )
    check(next(lines, None) is None, "trailing records")
    summary = []
    for d in DELAYS:
        record = dict(delay=d)
        for data, keys in (
            (refs, "before at after alive cuts intervals no_cut no_pair"),
            (
                cuts,
                "at_press F_error survival_error uptake_error contrast_error nonmonotone uptake_nonmonotone survivors gained lost transient revival",
            ),
            (pairs, "censored failure aligned comparisons date_diff outcome_diff"),
        ):
            sub = [r for r in data if r["delay"] == d]
            for k in keys.split():
                record[k] = sum(r[k] for r in sub)
        summary.append(record)
    out.mkdir(parents=True, exist_ok=True)
    for name, data in [
        ("references", refs),
        ("cuts", cuts),
        ("pairs", pairs),
        ("summary", summary),
    ]:
        save(out, name + ".csv", data)


if __name__ == "__main__":
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
