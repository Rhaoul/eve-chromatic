"""Intervene on archived A to B trajectories between 576 and 601."""

import lzma
import sys
from pathlib import Path
from itertools import product

from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_first_fields_576 import PAIRS, SPAN, prepare, arm
from time_space import verify, compile_test, STABLE_CODES, check, digest

SHA = "e6952e2dfea47181f842d386ce4210e583e3fe4594df6ff7d3da60be36540348"
ARMS = (21, 23, 29, 31)
CUTS = range(576, 601)


def field(i):
    return "XQEW"[i % 4] + str(i // 4) if i < 64 else "P" + str(i - 64)


def archive():
    raw = lzma.decompress(
        Path("docs/reports/data/p4_first_fields_576/runs.xz").read_bytes()
    )
    plan, _ = prepare()
    check(digest(raw) == SHA and len(raw) == len(plan) * 2 * SPAN, "archive")
    idx = {k: i for i, k in enumerate(plan)}
    paths = {}
    rows = []
    for d, m in PAIRS:
        for n, p in product(ARMS, range(2)):
            key = d, m, arm(n), 1
            base = (2 * idx[key] + p) * SPAN
            path = {576: plan[key]}
            for t in range(577, 602):
                j = base + 180 * (t - 577)
                row = path[t] = raw[j : j + 180]
                pre = path[t - 1]
                for i in range(16):
                    item = transition(pre, row, i, 0)
                    if i in range(6, 11):
                        x, q, e, w = pre[4 * i : 4 * i + 4]
                        rows.append(
                            dict(
                                delay=d,
                                mask=m,
                                branch=n,
                                probe=p,
                                tick=t,
                                cell=i,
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
            paths[d, m, n, p] = path
    return paths, rows


def design(paths):
    jobs = {}
    tests = []
    first = []
    for d, m in PAIRS:
        for n in ARMS[:-1]:
            for p in (0, 1):
                a, b = [paths[d, m, k, p] for k in (n, 31)]
                for t in range(576, 602):
                    diff = [field(i) for i in range(80) if a[t][i] != b[t][i]]
                    first.append(
                        dict(
                            delay=d,
                            mask=m,
                            branch=n,
                            probe=p,
                            tick=t,
                            fields=" ".join(diff),
                            delta8=a[t][32] - b[t][32],
                        )
                    )
            for t in CUTS:
                varied = [
                    i
                    for i in range(80)
                    if any(
                        paths[d, m, n, p][t][i] != paths[d, m, 31, p][t][i]
                        for p in range(2)
                    )
                ]
                groups = {
                    "none": (),
                    "pair": (28, 36),
                    "local": (32, 33, 34, 35, 72),
                    "ring": range(80),
                }
                groups.update({field(i): (i,) for i in varied})
                for name, ids in groups.items():
                    keys = []
                    for dest, src in ((n, 31), (31, n)):
                        for p in (0, 1):
                            a, b = [paths[d, m, k, p][t][:148] for k in (dest, src)]
                            state = bytearray(a)
                            for i in ids:
                                state[i] = b[i]
                            check(
                                all(
                                    x == (b[i] if i in ids else a[i])
                                    for i, x in enumerate(state)
                                ),
                                "swap",
                            )
                            key = t, p if t == 576 else 0, bytes(state)
                            jobs.setdefault(key, len(jobs))
                            keys.append(key)
                    tests.append((d, m, n, t, name, keys))
    return jobs, tests, first


def run(root, jobs):
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    source = Path("experiments/p4_local_576.c").read_text()
    (root / "pulse_576.h").write_text(source[: source.index("int main(")])
    lines = twice(root, "p4_chain_601", [f"{t} {p} {s.hex()}" for t, p, s in jobs])
    check(all(len(x) == 360 * (601 - k[0]) for k, x in zip(jobs, lines)), "width")
    raw = bytes.fromhex("".join(lines))
    out = root / "analysis"
    out.mkdir()
    (out / "runs.xz").write_bytes(lzma.compress(raw, preset=2))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    return out


def analyze(root, out, paths, jobs, tests):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(digest(raw) == (root / "sha256.txt").read_text().strip(), "digest")
    offset = 0
    results = {}
    for key in jobs:
        cut, p, pre = key
        end = offset + 180 * (601 - cut)
        results[key] = raw[offset:end]
        for j in range(offset, end, 180):
            row = raw[j : j + 180]
            for i in range(16):
                transition(pre, row, i, 0)
            pre = row
        offset = end
    check(offset == len(raw), "length")
    rows = []
    for d, m, n, t, name, keys in tests:
        record = dict(delay=d, mask=m, branch=n, cut=t, swap=name)
        for label, k, dest, src in (("fix", 0, n, 31), ("reverse", 2, 31, n)):
            values = []
            target = []
            own = []
            for p in range(2):
                track = results[keys[k + p]]
                ref = paths[d, m, dest, p]
                if name == "none":
                    check(
                        track == b"".join(ref[i] for i in range(t + 1, 602)), "control"
                    )
                check(
                    all(
                        track[(i - t - 1) * 180 + 144 : (i - t - 1) * 180 + 148]
                        == ref[i][144:148]
                        for i in range(t + 1, 602)
                    ),
                    "rng",
                )
                values.append(track[-148])
                target.append(paths[d, m, src, p][601][32])
                own.append(ref[601][32])
            check(delta(own) != delta(target), "contrast")
            record[label + "_free"], record[label + "_probe"] = values
            record[label + "_raw"] = int(values == target)
            record[label] = (
                "source"
                if delta(values) == delta(target)
                else "own"
                if delta(values) == delta(own)
                else "other"
            )
        record["both"] = int(record["fix"] == record["reverse"] == "source")
        rows.append(record)
    save(out, "swaps.csv", rows)
    print(
        len(jobs), "unique runs", offset // 180 * 16, "cell steps", len(rows), "tests"
    )


def delta(z):
    return z[1] - z[0]


if __name__ == "__main__":
    verify()
    paths, rows = archive()
    jobs, tests, first = design(paths)
    root = Path(sys.argv[1])
    if len(sys.argv) == 2:
        root = out = run(root, jobs)
    else:
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
    analyze(root, out, paths, jobs, tests)
    save(out, "terms.csv", rows)
    save(out, "differences.csv", first)
    verify()
