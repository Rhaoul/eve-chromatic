"""Reciprocal single-byte substitutions in the free paths after tick 599."""

import lzma
import sys
from pathlib import Path
from itertools import product

from cell_stability_summary import save
from p4_203 import transition
from p4_chain_601 import PAIRS, run
from p4_x6_x8_598 import SIGNS, prepare
from time_space import verify, check, digest

SOURCE = "b88ae81b077da8d0c6dee5d635b57cf49c1dfd9b02ef5701b76b121f6300234b"


def offsets(a, b):
    return [i for i in range(148) if a[i] != b[i]]


def design():
    old, _, tests = prepare()
    raw = lzma.decompress(Path("docs/reports/data/p4_x6_x8_598/runs.xz").read_bytes())
    check(digest(raw) == SOURCE and len(raw) == 540 * len(old), "history")
    tracks = {k: raw[i * 540 : (i + 1) * 540] for k, i in old.items()}
    jobs = []
    trials = []
    for d, m in PAIRS:
        for sign, h in product(SIGNS, (0, 1)):
            free, probe, _ = tests[d, m, sign, 70 + h, 42]
            donor, other, _ = tests[d, m, sign, 71 - h, 42]
            a, b, p = tracks[free], tracks[donor], tracks[probe]
            check(p == tracks[other] and (a[24], b[24]) == (77 + h, 78 - h), "pair")
            edited = a[:24] + b[24:25] + a[25:148]
            check(offsets(edited, a) == [24], "X6 only")
            trials.append((d, m, sign, h, a, b, p))
            for state in (a[:148], edited, p[:148]):
                jobs.append((599, 0, state))
    return jobs, trials


def analyze(root, out, jobs, trials):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(
        digest(raw) == (root / "sha256.txt").read_text().strip()
        and len(raw) == 360 * len(jobs),
        "archive",
    )
    terms = []
    results = []
    for j, (d, m, sign, h, a, b, p) in enumerate(trials):
        row = dict(delay=d, mask=m, sign=sign, receiver="AB"[h], donor="BA"[h])
        paths = []
        for r, kind in enumerate(("control", "swap", "probe")):
            idx = 3 * j + r
            prev = jobs[idx][2]
            tail = raw[360 * idx : 360 * (idx + 1)]
            if r != 1:
                check(tail == (a if r == 0 else p)[180:], "control")
            path = [prev]
            for i in range(2):
                state = tail[180 * i : 180 * (i + 1)]
                check(state[144:148] == a[324 + 180 * i : 328 + 180 * i], "rng")
                for cell in range(16):
                    item = transition(prev, state, cell, 0)
                    if 6 <= cell <= 9:
                        x, q, e, w = prev[4 * cell : 4 * cell + 4]
                        terms.append(
                            dict(
                                **row,
                                job=idx,
                                kind=kind,
                                tick=600 + i,
                                cell=cell,
                                x=x,
                                q=q,
                                e=e,
                                w=w,
                                mix=item["left"] * w
                                + item["right"] * (64 - w)
                                + 64 * x,
                                **item,
                            )
                        )
                prev = state[:148]
                path.append(prev)
            paths.append(path)
        ctrl, swap, probe = paths
        row["before"] = " ".join(map(str, offsets(a, b)))
        for i, state in enumerate(swap):
            t = 599 + i
            source = b[180 * i : 180 * i + 148]
            row[f"diff_{t}"] = " ".join(map(str, offsets(state, source)))
            for cell in range(6, 10):
                row[f"X{cell}_{t}"] = state[cell * 4]
        f, s = swap[2][32], probe[2][32]
        row.update(
            control_free=ctrl[2][32],
            probe=s,
            control_response=s - ctrl[2][32],
            response=s - f,
            donor_response=p[392] - b[392],
            match=int(s - f == p[392] - b[392]),
            raw=int((f, s) == (b[392], p[392])),
            x7_match=int(swap[1][28] == b[208]),
        )
        results.append(row)
    save(out, "outcomes.csv", results)
    save(out, "terms.csv", terms)
    print(len(jobs), "runs", len(jobs) * 32, "cell steps")


if __name__ == "__main__":
    verify()
    jobs, trials = design()
    root = Path(sys.argv[1])
    if len(sys.argv) == 2:
        root = out = run(root, jobs)
    else:
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
    analyze(root, out, jobs, trials)
    verify()
