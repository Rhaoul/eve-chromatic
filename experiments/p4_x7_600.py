"""Transfer only X7 after 600 between the two historical free controls."""

import lzma
import sys
from itertools import product
from pathlib import Path

from cell_stability_summary import save
from p4_203 import transition
from p4_chain_601 import PAIRS, run
from p4_x6_599 import SIGNS, offsets
from time_space import verify, check, digest

SOURCE = "e614a72300b9e448c5969bc933ca82ad299bb46c01b91a063f11a8c4cf1719ba"


def design():
    raw = lzma.decompress(Path("docs/reports/data/p4_x6_599/runs.xz").read_bytes())
    # Historical order within each direction: control, X6 swap, probe.
    keys = [(d, m, s, h) for d, m in PAIRS for s, h in product(SIGNS, (0, 1))]
    check(digest(raw) == SOURCE and len(raw) == 1080 * len(keys), "history")
    controls = {}
    for j, key in enumerate(keys):
        block = raw[j * 1080 : (j + 1) * 1080]
        controls[key] = block[:360], block[720:]
    jobs = []
    trials = []
    for d, m, s, h in keys:
        a, p = controls[d, m, s, h]
        b, other = controls[d, m, s, 1 - h]
        check(
            p == other
            and (a[24], a[28], b[24], b[28]) == (70 + h, 57 + h, 71 - h, 58 - h),
            "pair",
        )
        edited = a[:28] + b[28:29] + a[29:148]
        check(offsets(edited, a) == [28] and edited[24] == a[24], "X7 only")
        trials.append((d, m, s, h, a, b, p))
        jobs.extend((600, 0, pre) for pre in (a[:148], edited, p[:148]))
    return jobs, trials


def analyze(root, out, jobs, trials):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(
        digest(raw) == (root / "sha256.txt").read_text().strip()
        and len(raw) == 180 * len(jobs),
        "archive",
    )
    results, terms, diffs = [], [], []
    for j, (d, m, s, h, a, b, p) in enumerate(trials):
        key = dict(delay=d, mask=m, sign=s, receiver="AB"[h], donor="BA"[h])
        ctrl, swap, probe = [
            raw[i * 180 : (i + 1) * 180] for i in range(3 * j, 3 * j + 3)
        ]
        check(ctrl == a[180:] and probe == p[180:], "controls")
        for r, (kind, state) in enumerate(
            zip(("control", "swap", "probe"), (ctrl, swap, probe))
        ):
            idx = 3 * j + r
            pre = jobs[idx][2]
            check(state[144:148] == ctrl[144:148], "rng")
            for cell in range(16):
                item = transition(pre, state, cell, 0)
                x, q, e, w = pre[4 * cell : 4 * cell + 4]
                terms.append(
                    dict(
                        **key,
                        job=idx,
                        kind=kind,
                        cell=cell,
                        x=x,
                        q=q,
                        e=e,
                        w=w,
                        mix=item["left"] * w + item["right"] * (64 - w) + 64 * x,
                        **item,
                    )
                )
        edited = jobs[3 * j + 1][2]
        counts = {}
        for stage, actual, source in (
            ("before", a, b),
            ("after", edited, b),
            ("final", swap, b[180:]),
        ):
            unequal = offsets(actual, source)
            counts[stage] = len(unequal)
            for i in unequal:
                diffs.append(
                    dict(
                        **key, stage=stage, offset=i, actual=actual[i], source=source[i]
                    )
                )
        f, z = swap[32], probe[32]
        donor = b[180 + 32]
        check(donor != ctrl[32], "contrast")
        results.append(
            dict(
                **key,
                **counts,
                x6_kept=edited[24],
                x7_in=edited[28],
                x6_final=swap[24],
                x7_final=swap[28],
                control_free=ctrl[32],
                free=f,
                probe=z,
                control_response=z - ctrl[32],
                response=z - f,
                donor_response=p[212] - donor,
                match=int(z - f == p[212] - donor),
                raw=int((f, z) == (donor, p[212])),
            )
        )
    save(out, "outcomes.csv", results)
    save(out, "differences.csv", diffs)
    save(out, "terms.csv", terms)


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
