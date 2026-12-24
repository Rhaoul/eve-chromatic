"""Audit first emission independently and compare both silence clocks."""

import json
import lzma
import struct
import sys
from pathlib import Path
from cell_stability_summary import save
from p4_4d_energy import cohort, WIDTH
from time_space import check, digest

OLD = "397d6bfd8c989fc89f14d9394b1d79398f8c046a6fa6fc697d0c0c7c6bc14884"


def opening(q, diffusion):
    # At silent step i, emission needs A >= 1 and A//8 > q_i//4 - D_i.
    first = [0] * 256
    ceiling = 256
    passive = None
    for i, d in enumerate(diffusion):
        gap = max(0, q - 8 * i) // 4 - d
        lower = 2 * (i + 1) + max(1, 8 * (gap + 1))
        if lower < ceiling:
            first[lower:ceiling] = [21 + i] * (ceiling - lower)
            ceiling = lower
        if gap < 0:
            passive = i
            break
    return first, passive


def analyze(root, out):
    old = lzma.decompress(
        Path("docs/reports/data/p4_4d_energy/runs.bin.xz").read_bytes()
    )
    raw = lzma.decompress((root / "runs.bin.xz").read_bytes())
    meta = json.loads((root / "parity.json").read_text())
    states = cohort()
    check(
        digest(old) == OLD
        and digest(raw) == meta["sha256"]
        and meta["keys"] == [list(s[:3]) for s in states],
        "archives",
    )
    pos = 0
    rows = []
    for j, (n, b, D, pre, _) in enumerate(states):
        w = pre[3]
        diff = [
            (left * w + right * (64 - w)) // 128
            for left, right in struct.iter_unpack("BB", raw[pos : pos + 984])
        ]
        check(diff[0] == D, "initial diffusion")
        pos += 984
        last = None
        for q in range(4 * D, 256):
            block = raw[pos : pos + 2560]
            pos += 2560
            if q == 4 * D:
                check(
                    block
                    == b"".join(
                        old[i + 361 : i + WIDTH]
                        for i in range(j * 256 * WIDTH, (j + 1) * 256 * WIDTH, WIDTH)
                    ),
                    "4D replay",
                )
            expected, s0 = opening(q, diff)
            first, take, death, rev, x, e = zip(*struct.iter_unpack(">HHHHBB", block))
            check(list(first) == expected, "emission calendar")
            check(
                all(
                    bool(a or h) == (not t or bool(r))
                    for a, h, t, r in zip(x, e, death, rev)
                ),
                "end state",
            )
            alive = [not t for t in death]
            m = next((i for i, v in enumerate(alive) if v), None)
            stable = 1 + max((i for i, v in enumerate(alive) if not v), default=-1)
            s = first[m] - 21 if m is not None and first[m] else None
            row = dict(
                seed=n,
                base=b,
                D=D,
                q=q,
                offset=q - 4 * D,
                M=m,
                stable=stable if stable < 256 else None,
                S=s,
                S0=s0,
                advance=s0 - s if s0 is not None and s is not None else None,
                first=first[m] if m is not None else None,
                take=take[m] if m is not None else None,
                death_below=death[m - 1] if m else None,
                inversions=sum(v and not u for v, u in zip(alive, alive[1:])),
                survivors=sum(alive),
                revivals=sum(bool(r) for r in rev),
                late_deaths=sum(bool(f and t > f) for f, t in zip(first, death)),
            )
            for suffix, clock in [("", s), ("0", s0)]:
                threshold = 2 * clock + 3 if clock is not None else None
                row["error" + suffix] = (
                    m - threshold if m is not None and threshold is not None else None
                )
                row["fp" + suffix] = (
                    alive[threshold:].count(False) if threshold is not None else None
                )
                row["fn" + suffix] = (
                    alive[:threshold].count(True) if threshold is not None else None
                )
            row.update(dM=None, dS=None, step_error=None)
            if last and None not in (m, s, last["M"], last["S"]):
                row["dM"] = m - last["M"]
                row["dS"] = s - last["S"]
                row["step_error"] = row["dM"] - 2 * row["dS"]
            rows.append(row)
            last = row
    check(pos == len(raw), "length")
    out.mkdir(parents=True, exist_ok=True)
    save(out, "map.csv", rows)
    exceptions = [
        r
        for r in rows
        if r["offset"]
        and any(
            r[f] != 0
            for f in ("error", "error0", "step_error", "inversions", "late_deaths")
        )
    ]
    if exceptions:
        save(out, "exceptions.csv", exceptions)


if __name__ == "__main__":
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
