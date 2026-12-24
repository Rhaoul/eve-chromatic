"""Sweep all central energy levels on the archived 4D cohort."""

import csv
import json
import lzma
import struct
import sys
from pathlib import Path

from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from time_space import STABLE_CODES, check, compile_test, digest, verify

SOURCE = "728a5adc7e1ad5260052b56a5a17043e60145e8a719349161cebf4cdabffaa9f"
HISTORY = Path("docs/reports/data/p4_4d")
WIDTH = 371


def cohort():
    raw = lzma.decompress((HISTORY / "scan.txt.xz").read_bytes())
    check(digest(raw) == SOURCE, "source")
    with (HISTORY / "states.csv").open() as f:
        keys = [
            (int(r["seed"]), int(r["base"]), int(r["D"]))
            for r in csv.DictReader(f)
            if r["domain"] == "1"
        ]
    states = []
    lines = iter(raw.splitlines())
    for line in lines:
        if not line.startswith(b"S,"):
            continue
        _, n, d, b, prior, h = line.split(b",")
        pre = bytes.fromhex(h.decode())
        if int(d) != 16 or int(prior) or pre[0] or not 3 <= pre[2] <= 9:
            continue
        D = (pre[60] * pre[3] + pre[4] * (64 - pre[3])) // 128
        for _ in range(4 * D + 1):
            control = next(lines).split(b",")
        check(control[0] == b"Q" and int(control[1]) == 4 * D, "historical charge")
        states.append((int(n), int(b), D, pre, tuple(map(int, control[2:]))))
    check(len(states) == 80 and [s[:3] for s in states] == keys, "domain")
    return states


def collect(root):
    verify()
    states = cohort()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=777001)
    jobs = [f"{n} {b} {pre.hex()}" for n, b, _, pre, _ in states]
    lines = twice(root, "p4_4d_energy", jobs)
    check(all(len(x) == 256 * WIDTH * 2 for x in lines), "layout")
    data = bytes.fromhex("".join(lines))
    verify()
    out = root / "analysis"
    out.mkdir()
    (out / "runs.bin.xz").write_bytes(lzma.compress(data, preset=2))
    (out / "parity.json").write_text(
        json.dumps(
            dict(source=SOURCE, sha256=digest(data), keys=[s[:3] for s in states]),
            indent=2,
        )
        + "\n"
    )
    return out


def analyze(root, out):
    states = cohort()
    meta = json.loads((root / "parity.json").read_text())
    data = lzma.decompress((root / "runs.bin.xz").read_bytes())
    check(
        meta["source"] == SOURCE
        and meta["sha256"] == digest(data)
        and meta["keys"] == [list(s[:3]) for s in states]
        and len(data) == 80 * 256 * WIDTH,
        "archive",
    )
    rows = []
    for i, (n, b, D, pre, control) in enumerate(states):
        alive = []
        events = []
        for e in range(256):
            pos = (i * 256 + e) * WIDTH
            a, z = data[pos : pos + 180], data[pos + 180 : pos + 360]
            energy, first, take, death, rev, x512, e512 = struct.unpack_from(
                ">BHHHHBB", data, pos + 360
            )
            check(energy == e and not a[148] and not z[148], "order and input")
            fixed = bytearray(pre)
            fixed[1:3] = bytes((4 * D, e))
            for prev, row in ((fixed, a), (a, z)):
                for j in range(16):
                    transition(prev, row, j, 0)
            for t, row in ((21, a), (22, z)):
                if not first or first >= t:
                    check(bool(row[0]) == (first == t), "first signal")
                if not take or take >= t:
                    check(bool(row[164]) == (take == t), "first uptake")
                if not death or death >= t:
                    check((row[0] == row[2] == 0) == (death == t), "death")
            check(
                (death == 20) == (e == 0)
                and bool(x512 or e512) == (not death or bool(rev)),
                "endpoint",
            )
            if e == pre[2]:
                check(
                    (a[148], a[0], take, death, rev, x512, e512) == control,
                    "historical replay",
                )
            alive.append(not death)
            events.append((first, take, death, rev, a[0], z[0], z[2], x512, e512))
        minimum = next((e for e, v in enumerate(alive) if v), 256)
        stable = 1 + max((e for e, v in enumerate(alive) if not v), default=-1)
        rows.append(
            dict(
                seed=n,
                base=b,
                D=D,
                q=4 * D,
                original=pre[2],
                minimum=minimum,
                stable=stable,
                inversions=sum(x and not y for x, y in zip(alive, alive[1:])),
                survivors=sum(alive),
                fp=sum(not v for v in alive[5:]),
                fn=sum(alive[:5]),
                fp_low=sum(not v for v in alive[5:10]),
                revivals=sum(bool(r[3]) for r in events),
                death4=events[4][2],
                first5=events[5][0],
                take5=events[5][1],
                signal22_E5=events[5][5],
                energy22_E5=events[5][6],
                early_low=sum(r[0] == 21 for r in events[:10]),
                early_high=sum(r[0] == 21 for r in events[10:]),
            )
        )
    out.mkdir(parents=True, exist_ok=True)
    save(out, "states.csv", rows)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        path = collect(Path(sys.argv[1]))
        analyze(path, path)
    else:
        analyze(Path(sys.argv[1]), Path(sys.argv[2]))
