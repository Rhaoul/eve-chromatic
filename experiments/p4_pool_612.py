"""Common cell 5 inputs. Compare the two original histories until reunion."""

import sys
import lzma
from pathlib import Path
from itertools import product
from collections import Counter

from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_follow_601 import SPAN, offsets
from p4_chain_601 import PAIRS
from p4_x6_599 import SIGNS
from time_space import verify, check, compile_test, STABLE_CODES, digest

SHA = "b19776e60beb73f9a203b745e9aa6117364be0b6d37d6461fdfe530c71a1b35b"
LEVELS = (1, 4, 8, 16, 32, 48, 64, 96, 128, 255)


def frame(path, t):
    j = 180 * (t - 602)
    return path[j : j + 180]


def design():
    raw = lzma.decompress(Path("docs/reports/data/p4_follow_601/runs.xz").read_bytes())
    check(digest(raw) == SHA and len(raw) == 48 * SPAN, "history")
    jobs, refs, links = {}, {}, []
    for i, ((d, m), sign) in enumerate(product(PAIRS, SIGNS)):
        # In each group A control is first and B receiving X7 from A is fifth.
        paths = tuple(raw[j * SPAN : (j + 1) * SPAN] for j in (6 * i, 6 * i + 4))
        for t in range(612, 621):
            a, b = (frame(p, t) for p in paths)
            check(offsets(a, b) == [69] and (a[69], b[69]) == (63, 64), "trace")
        for cut in (611, 612):
            initial = tuple(frame(p, cut)[:148] for p in paths)
            grid = [(0, 0, 0)] + [
                (s, e, v)
                for s in range(cut + 1, 621)
                if cut == 612 or s == 612
                for e in range(s, 621)
                for v in LEVELS
            ]
            for first, last, v in grid:
                key = cut, first, last, v, initial
                idx = jobs.setdefault(key, len(jobs))
                if key in refs:
                    check(refs[key] == paths, "duplicate controls")
                refs[key] = paths
                links.append(dict(delay=d, mask=m, sign=sign, job=idx))
    return jobs, refs, links


def collect(root, jobs):
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    inputs = [f"{cut} {s} {e} {v} {a.hex()}{b.hex()}" for cut, s, e, v, (a, b) in jobs]
    lines = twice(root, "p4_pool_612", inputs)
    raw = b"".join(bytes.fromhex(line) for line in lines)
    check(all(len(line) % 720 == 0 and line for line in lines), "frames")
    out = root / "analysis"
    out.mkdir()
    (out / "runs.xz").write_bytes(lzma.compress(raw, preset=2))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    return out


def analyze(root, out, jobs, refs, links):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(digest(raw) == (root / "sha256.txt").read_text().strip(), "archive")
    pos = 0
    results = []
    details = []
    for key, idx in jobs.items():
        cut, s, e, v, prev = key
        history = refs[key]
        firsts = dict.fromkeys(("uptake", "ring", "X5", "X8", "bit", "effect"))
        reunion = None
        margins = []
        stocks = []
        isolated = offsets(*prev) == [69]
        for t in range(cut + 1, 1133):
            a, b = raw[pos : pos + 180], raw[pos + 180 : pos + 360]
            pos += 360
            check(len(b) == 180 and a[144:148] == b[144:148], "rng")
            strength = v if s <= t <= e else 0
            info = dict(job=idx, tick=t, input=strength)
            for h, (pre, row, p) in enumerate(zip(prev, (a, b), history)):
                check(row[153] == strength, "input")
                if not v or t < s:
                    check(row == frame(p, t), "control")
                for c in range(16):
                    item = transition(pre, row, c, 0)
                    if c == 5:
                        demand = (
                            min(12, 4 + pre[20] // 16, 255 - pre[22]) if pre[20] else 0
                        )
                        stocks.append(pre[69])
                        margins.append(pre[69] - demand)
                        for label, value in dict(
                            stock=pre[69],
                            demand=demand,
                            take=item["uptake"],
                            pool=row[69],
                            X5=row[20],
                            X8=row[32],
                        ).items():
                            info[label + str(h)] = value
            if t == 612:
                isolated = offsets(a, b) == [69]
            checks = (
                a[169] != b[169],
                a[:64] != b[:64],
                a[20] != b[20],
                a[32] != b[32],
                (a[32] >= 84) != (b[32] >= 84),
                t == s and a[20] != frame(history[0], t)[20],
            )
            for label, flag in zip(firsts, checks):
                if flag and firsts[label] is None:
                    firsts[label] = t
            info["offsets"] = " ".join(map(str, offsets(a, b)))
            details.append(info)
            prev = a, b
            if a[:148] == b[:148]:
                reunion = t
                break
        if not v:
            check(reunion == 621, "baseline")
        results.append(
            dict(
                job=idx,
                cut=cut,
                start=s,
                end=e,
                amplitude=v,
                isolated=int(isolated),
                **firsts,
                min_stock=min(stocks),
                min_margin=min(margins),
                reunion=reunion,
                shift=reunion - 621 if reunion else None,
            )
        )
    check(pos == len(raw), "length")
    save(out, "links.csv", links)
    save(out, "summary.csv", results)
    save(out, "ticks.csv", details)
    (out / "ticks.csv.xz").write_bytes(
        lzma.compress((out / "ticks.csv").read_bytes(), preset=2)
    )
    print(
        len(jobs),
        "runs",
        len(details) * 32,
        "cell steps",
        Counter(
            (x["cut"], x["isolated"], bool(x["ring"]), bool(x["X8"])) for x in results
        ),
    )


if __name__ == "__main__":
    verify()
    jobs, refs, links = design()
    root = Path(sys.argv[1])
    if len(sys.argv) == 2:
        root = out = collect(root, jobs)
    else:
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
    analyze(root, out, jobs, refs, links)
    verify()
