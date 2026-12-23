"""Recount all cell budgets from the passive P4 archive."""

import csv
import json
import lzma
import sys
from itertools import product
from pathlib import Path
from p4_budget import SEEDS, check, digest

PRE = [
    ("P1", 1, 244),
    ("P2", 245, 256),
    ("P3", 257, 257),
    ("P4", 258, 260),
    ("prep", 1, 260),
]
POST = [("early", 1, 23), ("late", 24, 512), ("post", 1, 512)]
CELLS = (0, 1, 15)


def budget(buf, initial, start, end):
    segment = buf[(start - 1) * 12 : end * 12]
    rows = []
    for j in range(3):
        offset = j * 4
        before = initial[j] if start == 1 else buf[(start - 2) * 12 + offset + 3]
        u, b, a = [sum(segment[offset + k :: 12]) for k in range(3)]
        after = segment[-12 + offset + 3]
        check(before + u - b - a == after, "balance")
        rows.extend([before, u, b, a, after])
    e, u, b, a, f, g, v, c, h, z = rows[:10]
    return rows + [g - e, v - u, b - c, a - h, z - f]


def main(root, out):
    raw = lzma.decompress((root / "scan.txt.xz").read_bytes())
    check(
        digest(raw) == json.loads((root / "parity.json").read_text())["sha256"],
        "archive",
    )
    grid = product(SEEDS, range(33))
    totals = {}
    mismatch = 0
    prepared = None
    fields = [
        f"{label}{i}" for i in CELLS for label in ("start", "U", "B", "A", "end")
    ] + ["Dstart", "absorption", "basal", "activity", "Dend"]
    out.mkdir(parents=True, exist_ok=True)
    with (out / "windows.csv").open("w", newline="") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow(["seed", "delay", "death", "window", *fields])
        for line in raw.splitlines():
            if line.startswith(b"T,"):
                continue
            tag, n, d, death, hexdata = line.split(b",")
            n, d, death = map(int, (n, d, death))
            buf = bytes.fromhex(hexdata.decode())
            check(
                tag == b"L"
                and next(grid) == (n, d)
                and len(buf) == 12 * (512 if d else 260),
                "layout",
            )
            initial = prepared if d else [128] * 3
            check(initial is not None, "missing preparation")
            for j in range(3):
                previous = initial[j]
                for u, b, a, e in zip(
                    *(buf[4 * j + k :: 12] for k in range(4)), strict=True
                ):
                    check(
                        b == min(2, previous + u) and previous + u - b - a == e, "tick"
                    )
                    previous = e
            mismatch += sum(
                buf[t + 4 : t + 8] != buf[t + 8 : t + 12]
                for t in range(0, len(buf), 12)
            )
            if not d:
                prepared = [buf[-9], buf[-5], buf[-1]]
            windows = POST[:] if d else PRE
            if death:
                windows.append(("until", 1, death))
                check(buf[12 * (death - 1) + 3] == 0, "death energy")
            for name, start, end in windows:
                values = budget(buf, initial, start, end)
                writer.writerow([n, d, death, name, *values])
                for group in ["all", "dead" if death else "alive"] if d else ["all"]:
                    key = (name, group)
                    row = totals.setdefault(key, [0] * 24)
                    delta = values[-1] if not d else 2 * values[-5] - values[-1]
                    row[0] += 1
                    row[1 + (delta == 0) + 2 * (delta < 0)] += 1
                    for j, v in enumerate(values, 4):
                        row[j] += v
    check(next(grid, None) is None, "coverage")
    print("mirror differences", mismatch)
    with (out / "summary.csv").open("w", newline="") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow(
            ["window", "group", "n", "positive", "zero", "negative", *fields]
        )
        for key, row in totals.items():
            writer.writerow([*key, *row])


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
