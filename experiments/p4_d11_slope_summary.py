"""Audit the moving energy boundary and classify departures from preregistration."""

import json
import lzma
import sys
from itertools import product
from pathlib import Path
from cell_stability_summary import save
from p4_203 import transition
from p4_d11_slope import cuts, natural, check, digest, SOURCE

FIELDS = "seed base cut energy death revival first_take first_signal aligned basal activity uptake signal23 energy23 signal512 energy512".split()


def audit_edge(r, data, states):
    n, b, c, e = [r[k] for k in FIELDS[:4]]
    if e not in (2 * (23 - c), 2 * (23 - c) + 1):
        check(not data, "extra edge")
        return
    prev = bytearray(states[n, b, c])
    prev[2] = e
    buf = bytes.fromhex(data.decode())
    check(len(buf) == (24 - c) * 180, "edge length")
    flows = [0, 0, 0]
    for t in range(c + 1, 25):
        j = 180 * (t - c - 1)
        row = buf[j : j + 180]
        item = transition(prev, row, 0, 0)
        if c < 22 and t == c + 1:
            target = bytearray(states[n, b, c + 1])
            target[2] = e - 2
            check((target == row[:148]) == r["aligned"], "state match")
        if t <= 23:
            for i, k in enumerate(("basal", "activity", "uptake")):
                flows[i] += item[k]
        if t == 23:
            check((row[0], row[2]) == (r["signal23"], r["energy23"]), "tick 23")
        prev = row
    check(flows == [r[k] for k in ("basal", "activity", "uptake")], "budget")
    check(
        (row[164] > 0) == (r["first_take"] == 24)
        if r["first_take"] in (0, 24)
        else True,
        "uptake",
    )


def analyze(root, out):
    old = natural()
    states = cuts(old)
    meta = json.loads((root / "parity.json").read_text())
    raw = lzma.decompress((root / "runs.txt.xz").read_bytes())
    check(
        meta["source"] == SOURCE
        and meta["seeds"] == list(old)
        and digest(raw) == meta["sha256"],
        "archive",
    )
    runs = {}
    grid = product(old, (33, 34), range(14, 23), range(1, 23))
    for line, key in zip(raw.splitlines(), grid, strict=True):
        parts = line.split(b",")
        r = dict(zip(FIELDS, map(int, parts[:-1]), strict=True))
        check(tuple(r[k] for k in FIELDS[:4]) == key, "order")
        n, b, c, e = key
        audit_edge(r, parts[-1], states)
        m = 2 * (23 - c) + 1
        survives = e >= m
        r["mechanism"] = int(
            not r["revival"]
            and (
                (
                    not r["death"]
                    and r["first_signal"] == 23
                    and r["first_take"] == 24
                    and r["signal23"] > 0
                )
                if survives
                else (r["death"] == c + (e + 1) // 2 and not r["first_take"])
            )
        )
        runs[key] = r
    profiles = []
    for n, b in product(old, (33, 34)):
        last = None
        for c in range(14, 23):
            rows = [runs[n, b, c, e] for e in range(1, 23)]
            live = [not r["death"] for r in rows]
            minimum = next((r["energy"] for r in rows if not r["death"]), 0)
            other = [runs[n, 67 - b, c, e]["death"] for e in range(1, 23)]
            profiles.append(
                dict(
                    seed=n,
                    base=b,
                    cut=c,
                    minimum=minimum,
                    expected=2 * (23 - c) + 1,
                    step=None if last is None else minimum - last,
                    monotone=int(live == sorted(live)),
                    mechanism_errors=sum(not r["mechanism"] for r in rows),
                    date_disagreements=sum(
                        r["death"] != d for r, d in zip(rows, other)
                    ),
                    outcome_disagreements=sum(
                        bool(r["death"]) != bool(d) for r, d in zip(rows, other)
                    ),
                )
            )
            last = minimum
    out.mkdir(parents=True, exist_ok=True)
    save(out, "profiles.csv", profiles)
    save(out, "outcomes.csv", list(runs.values()))
    # Post hoc diagnostic, separate from the preregistered mechanism score.
    early = []
    for (n, b, c, e), r in runs.items():
        if c >= 22 or r["first_signal"] not in (22, 23):
            continue
        # Until the first signal, only central energy can differ from
        # the reference. Reconstruct the tick-22 drive from that prefix.
        pre = states[n, b, 21]
        check(pre[0] == 0 and pre[4] == pre[60], "silent symmetric prefix")
        available = e - 2 * (22 - c)
        drive = pre[4] // 2 - pre[1] // 4 + available // 8
        if drive > 0 or r["first_signal"] == 22:
            early.append(
                dict(
                    seed=n,
                    base=b,
                    cut=c,
                    energy=e,
                    neighbor=pre[4],
                    charge=pre[1],
                    available22=available,
                    drive22=drive,
                    first_signal=r["first_signal"],
                    first_take=r["first_take"],
                )
            )
    if early:
        save(out, "exploratory.csv", early)


if __name__ == "__main__":
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
