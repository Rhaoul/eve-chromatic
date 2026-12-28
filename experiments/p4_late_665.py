"""Exhaustive paired field transfers from 665 through 709."""

import sys
import lzma
from pathlib import Path
from itertools import product, combinations

from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_x5_626 import SPAN, DELAYS
from p4_follow_601 import offsets
from time_space import verify, check, compile_test, STABLE_CODES, digest

SHA = "6b11db43ba78ef52ebb796c096202d80227ab0a43107a54c1f3fcec2e9ec7e1e"
WIDTH = 44 * 180


def label(i):
    if i < 64:
        return "XQEW"[i % 4] + str(i // 4)
    if i < 80:
        return "P" + str(i - 64)
    return "byte" + str(i)


def name(group):
    return "+".join(label(i) for i in sorted(group)) or "none"


def subsets(ids):
    for n in range(len(ids) + 1):
        for g in combinations(sorted(ids), n):
            yield frozenset(g)


def prepare():
    raw = lzma.decompress(Path("docs/reports/data/p4_x5_626/runs.xz").read_bytes())
    check(digest(raw) == SHA and len(raw) == 8 * SPAN, "X5 archive")
    jobs = {}
    paths = {}
    variable = {}
    diff = []
    for i, d in enumerate(DELAYS):
        for x in (69, 70):
            # L control vs L signal on H, or H signal on L vs H control.
            for h, j in enumerate((0, 3) if x == 69 else (1, 2)):
                start = (4 * i + j) * SPAN + (665 - 627) * 180
                paths[d, x, h] = raw[start : start + 180 + WIDTH]
            a, b = [paths[d, x, h] for h in range(2)]
            check(
                a[32:WIDTH:180] == b[32:WIDTH:180]
                and (a[WIDTH + 32], b[WIDTH + 32]) == (44, 43),
                "contrast",
            )
            for t in range(665, 710):
                k = (t - 665) * 180
                for pos in offsets(a[k : k + 148], b[k : k + 148]):
                    diff.append(
                        dict(
                            delay=d,
                            initial=x,
                            tick=t,
                            offset=pos,
                            field=label(pos),
                            L=a[k + pos],
                            H=b[k + pos],
                        )
                    )
            ids = variable[d, x] = frozenset(offsets(a, b))
            check(len(ids) <= 12, "exhaustive range")
            for group, h in product(subsets(ids), range(2)):
                own, source = (a, b) if not h else (b, a)
                state = bytearray(own[:148])
                for pos in group:
                    state[pos] = source[pos]
                check(
                    set(offsets(state, own)) == group
                    and set(offsets(state, source)) == ids - group,
                    "exchange",
                )
                jobs[d, x, group, h] = bytes(state)
    return jobs, paths, variable, diff


def collect(root, jobs):
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    lines = twice(root, "p4_late_665", [state.hex() for state in jobs.values()])
    check(all(len(x) == WIDTH * 2 for x in lines), "width")
    raw = bytes.fromhex("".join(lines))
    out = root / "analysis"
    out.mkdir()
    (out / "runs.xz").write_bytes(lzma.compress(raw, preset=2))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    return out


def analyze(root, out, jobs, paths, variable, diff):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(
        len(raw) == len(jobs) * WIDTH
        and digest(raw) == (root / "sha256.txt").read_text().strip(),
        "archive",
    )
    runs = {}
    details = []
    for idx, ((d, x, g, h), pre) in enumerate(jobs.items()):
        block = raw[idx * WIDTH : (idx + 1) * WIDTH]
        own = paths[d, x, h][180:]
        donor = paths[d, x, 1 - h][180:]
        if not g:
            check(block == own, "intact")
        if g == variable[d, x]:
            check(block == donor, "full")
        for j in range(0, WIDTH, 180):
            row = block[j : j + 180]
            check(row[144:148] == own[j + 144 : j + 148] and row[153] == 0, "rng/input")
            for c in range(16):
                transition(pre, row, c, 0)
            pre = row
        sig = block[32::180]
        target = donor[32::180]
        early = [
            i for i, (u, v) in enumerate(zip(sig[:-1], target[:-1]), 666) if u != v
        ]
        hit = sig[-1] == target[-1]
        runs[d, x, g, h] = (hit, hit and not early)
        details.append(
            dict(
                delay=d,
                initial=x,
                fields=name(g),
                receiver="LH"[h],
                job=idx,
                X8=sig[-1],
                match="donor"
                if hit
                else "receiver"
                if sig[-1] == own[-148]
                else "third",
                early=len(early),
                first=early[0] if early else None,
                bit_diffs=sum((u >= 84) != (v >= 84) for u, v in zip(sig, target)),
                after=len(variable[d, x] - g),
                final=len(offsets(pre, donor[-180:])),
            )
        )
    summaries = []
    minima = []
    for crit, metric in enumerate(("709", "series")):
        wins = {}
        for pair, ids in variable.items():
            d, x = pair
            wins[pair] = {
                g for g in subsets(ids) if all(runs[d, x, g, h][crit] for h in range(2))
            }
        union = frozenset.union(*variable.values())
        wins["all", "all"] = {
            g
            for g in subsets(union)
            if all(g & ids in wins[p] for p, ids in variable.items())
        }
        for (d, x), success in wins.items():
            ids = variable.get((d, x), union)
            minimal = []
            for g in sorted(success, key=lambda g: (len(g), name(g))):
                if not any(k < g for k in minimal):
                    minimal.append(g)
            size = min(map(len, success))
            common = frozenset.intersection(*success)
            key = dict(criterion=metric, delay=d, initial=x)
            summaries.append(
                dict(
                    **key,
                    tests=2 ** len(ids),
                    wins=len(success),
                    size=size,
                    mandatory=name(common),
                    minimal=len(minimal),
                    losses=sum(
                        (g | {i}) not in success for g in success for i in ids - g
                    ),
                )
            )
            for g in minimal:
                minima.append(
                    dict(
                        **key, fields=name(g), size=len(g), smallest=int(len(g) == size)
                    )
                )
    for file, rows in [
        ("natural", diff),
        ("outcomes", details),
        ("summary", summaries),
        ("minima", minima),
    ]:
        save(out, file + ".csv", rows)


if __name__ == "__main__":
    verify()
    jobs, paths, variable, diff = prepare()
    root = Path(sys.argv[1])
    if len(sys.argv) == 2:
        root = out = collect(root, jobs)
    else:
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
    analyze(root, out, jobs, paths, variable, diff)
    verify()
