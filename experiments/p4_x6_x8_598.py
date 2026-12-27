"""Cross two signals once in the corrected free states after 598."""

import lzma
import sys
from itertools import product
from pathlib import Path

from cell_stability_summary import save
from p4_chain_601 import PAIRS, run
from p4_relay_597 import audit
from p4_x7_598 import design
from time_space import check, digest, verify

SHA = "7e9c8b1e5ec5052903bfd2cc6b2b466d500dbe123c5c91a1fa3f733fc03d9fc9"
SIGNS = ("X7+", "X7-")
GRID = list(product((70, 71), (41, 42)))


def prepare():
    old, _, ids = design()
    raw = lzma.decompress(Path("docs/reports/data/p4_x7_598/runs.xz").read_bytes())
    check(digest(raw) == SHA and len(raw) == 540 * len(old), "history")
    jobs, refs, tests = {}, {}, {}
    for d, m in PAIRS:
        for sign in SIGNS:
            base = ids[d, m, sign, 0, 1]
            probe = ids[d, m, sign, 1, 0]
            pre = base[2]
            check(
                pre[28] == 83
                and (pre[24], pre[32]) == ((71, 42) if sign == "X7+" else (70, 41)),
                "start",
            )
            for key in (base, probe):
                i = old[key] * 540
                refs[key] = raw[i : i + 540]
            for a, b in GRID:
                state = bytearray(pre)
                state[24], state[32] = a, b
                check(
                    len(state) == 148
                    and all(
                        v == {24: a, 32: b}.get(i, pre[i]) for i, v in enumerate(state)
                    ),
                    "exchange",
                )
                free = 598, 0, bytes(state)
                for k in (free, probe):
                    jobs.setdefault(k, len(jobs))
                tests[d, m, sign, a, b] = free, probe, base
    check(len(tests) == 32 and refs.keys() <= jobs.keys(), "coverage")
    return jobs, refs, tests


def states(key, tracks):
    yield key[2]
    for i in range(0, 540, 180):
        yield tracks[key][i : i + 148]


def analyze(root, out, jobs, refs, tests):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(
        len(raw) == 540 * len(jobs)
        and digest(raw) == (root / "sha256.txt").read_text().strip(),
        "archive",
    )
    tracks = {k: raw[i * 540 : (i + 1) * 540] for k, i in jobs.items()}
    audit(tracks, refs, out)
    results = {}
    differences = []
    effects = []
    for key, (free, probe, base) in tests.items():
        d, m, sign, a, b = key
        row = dict(
            delay=d, mask=m, sign=sign, x6=a, x8=b, free=jobs[free], probe=jobs[probe]
        )
        for t, (f, p, h) in enumerate(
            zip(states(free, tracks), states(probe, tracks), states(base, tracks)), 598
        ):
            check(f[144:] == p[144:] == h[144:], "rng")
            for i in range(6, 10):
                row[f"X{i}_{t}"] = f[4 * i]
                row[f"probe_X{i}_{t}"] = p[4 * i]
        diff = row["probe_X8_601"] - row["X8_601"]
        row.update(
            response=diff,
            target=int(diff == -1),
            raw=int((row["X8_601"], row["probe_X8_601"]) == (24, 23)),
        )
        results[key] = row
    for d, m in PAIRS:
        for a, b in GRID:
            plus, minus = [tests[d, m, s, a, b][0] for s in SIGNS]
            for t, (x, y) in enumerate(
                zip(states(plus, tracks), states(minus, tracks)), 598
            ):
                offsets = [i for i in range(148) if x[i] != y[i]]
                differences.append(
                    dict(
                        delay=d,
                        mask=m,
                        x6=a,
                        x8=b,
                        tick=t,
                        count=len(offsets),
                        offsets=" ".join(map(str, offsets)),
                    )
                )
        for s, metric in product(SIGNS, ("X7_599", "response")):
            ll, lh, hl, hh = [results[d, m, s, a, b][metric] for a, b in GRID]
            effects.append(
                dict(
                    delay=d,
                    mask=m,
                    sign=s,
                    metric=metric,
                    x6_at41=hl - ll,
                    x6_at42=hh - lh,
                    x8_at70=lh - ll,
                    x8_at71=hh - hl,
                    interaction=hh - lh - hl + ll,
                )
            )
    save(out, "outcomes.csv", list(results.values()))
    save(out, "differences.csv", differences)
    save(out, "effects.csv", effects)


if __name__ == "__main__":
    verify()
    jobs, refs, tests = prepare()
    root = Path(sys.argv[1])
    if len(sys.argv) == 2:
        root = out = run(root, jobs)
    else:
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
    analyze(root, out, jobs, refs, tests)
    verify()
