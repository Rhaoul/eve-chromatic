"""Stimulated and autonomous paired continuations of the Q3/Q4 trace."""

import sys
import lzma
from pathlib import Path
from itertools import product

from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_follow_601 import offsets
from p4_late_1132 import WIDTH, ARMS
from p4_late_770 import design
from p4_pool_612 import LEVELS
from time_space import verify, check, compile_test, STABLE_CODES, digest

SHA = "cde344c0b41ea2c35d5f090b91623db87cbe11760e3cbe512b23bd769132093f"
GRID = [(0, 0), *product(LEVELS, range(1, 17))]
SPAN = 512 * 180
METRICS = ("X4", "X5", "X8", "bit")


def sources():
    jobs, _, _ = design()
    raw = lzma.decompress(Path("docs/reports/data/p4_late_1132/runs.xz").read_bytes())
    check(digest(raw) == SHA and len(raw) == len(jobs) * WIDTH, "history")
    ends = [(list(jobs).index((3, 70, 1, arm)) + 1) * WIDTH for arm in ARMS]
    pair = [raw[i - 180 : i - 32] for i in ends]
    check(
        offsets(*pair) == [13, 17]
        and [(x[13], x[17]) for x in pair] == [(26, 55), (24, 54)],
        "pair",
    )
    return pair


def collect(root, pair):
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    base = twice(root, "p4_follow_601", ["601 " + x.hex() for x in pair])
    inputs = [f"{v} {n} {x.hex()}" for v, n in GRID for x in pair]
    lines = twice(root, "p4_cell4_1133", inputs)
    check(lines[:2] == base and all(len(x) == SPAN * 2 for x in lines), "baseline")
    raw = bytes.fromhex("".join(lines))
    out = root / "analysis"
    out.mkdir()
    (out / "runs.xz").write_bytes(lzma.compress(raw, preset=2))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    return out


def stats(record, name, values, n):
    diffs = [(i, x) for i, x in enumerate(values, 1133) if x]
    record[name + "_count"] = len(diffs)
    record[name + "_first"] = diffs[0][0] if diffs else None
    record[name + "_last"] = diffs[-1][0] if diffs else None
    record[name + "_max"] = max((abs(x) for _, x in diffs), default=0)
    record[name + "_active"] = sum(i <= 1132 + n for i, _ in diffs)


def analyze(root, out, pair):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(
        digest(raw) == (root / "sha256.txt").read_text().strip()
        and len(raw) == len(GRID) * 2 * SPAN,
        "archive",
    )
    runs = {
        g: tuple(raw[k * SPAN : (k + 1) * SPAN] for k in (2 * i, 2 * i + 1))
        for i, g in enumerate(GRID)
    }
    summary, ticks, minimum = [], [], []
    base = {}
    for (v, n), paths in runs.items():
        key = dict(amplitude=v, duration=n)
        prev = pair
        reunion = None
        if n:
            for a, b in zip(paths, runs[v, 16]):
                check(a[: n * 180] == b[: n * 180], "prefix")
        series = {k: [] for k in METRICS}
        for j in range(0, SPAN, 180):
            t = 1133 + j // 180
            rows = [p[j : j + 180] for p in paths]
            a, b = rows
            for pre, row in zip(prev, rows):
                check(
                    row[144:148] == raw[j + 144 : j + 148]
                    and row[152] == (v if t <= 1132 + n else 0),
                    "input/rng",
                )
                for c in range(16):
                    transition(pre, row, c, 0)
            prev = rows
            if a[:148] == b[:148]:
                if reunion is None:
                    reunion = t
            else:
                check(reunion is None, "reunion")
            info = dict(
                **key, tick=t, active=int(t <= 1132 + n), state_bytes=len(offsets(a, b))
            )
            for metric, i in zip(METRICS, (16, 20, 32, 32)):
                x, y = (
                    (a[i], b[i])
                    if metric != "bit"
                    else (int(a[i] >= 84), int(b[i] >= 84))
                )
                info[metric + "_A"] = x
                info[metric + "_B"] = y
                series[metric].append(x - y)
            ticks.append(info)
        if not v:
            base = series
        for metric, values in series.items():
            r = dict(
                **key,
                metric=metric,
                reunion=reunion,
                final_bytes=ticks[-1]["state_bytes"],
            )
            control = base[metric]
            stats(r, "gap", values, n)
            stats(r, "contrast", [a - b for a, b in zip(values, control)], n)
            stats(r, "new", [a if not b else 0 for a, b in zip(values, control)], n)
            stats(r, "lost", [b if not a else 0 for a, b in zip(values, control)], n)
            stats(
                r,
                "changed",
                [a - b if a and b else 0 for a, b in zip(values, control)],
                n,
            )
            check(
                r["contrast_count"]
                == sum(r[k + "_count"] for k in ("new", "lost", "changed")),
                "categories",
            )
            summary.append(r)
    for v, m in product(LEVELS, METRICS):
        group = [r for r in summary if r["amplitude"] == v and r["metric"] == m]
        result = dict(amplitude=v, metric=m)
        for k in ("gap", "contrast", "new", "lost", "changed"):
            hits = [r for r in group if r[k + "_count"]]
            result[k + "_durations"] = len(hits)
            result[k + "_shortest"] = min((r["duration"] for r in hits), default=None)
        minimum.append(result)
    save(out, "summary.csv", summary)
    save(out, "durations.csv", minimum)
    save(out, "ticks.csv", ticks)
    (out / "ticks.csv.xz").write_bytes(
        lzma.compress((out / "ticks.csv").read_bytes(), preset=2)
    )


if __name__ == "__main__":
    verify()
    pair = sources()
    root = Path(sys.argv[1])
    if len(sys.argv) == 2:
        root = out = collect(root, pair)
    else:
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
    analyze(root, out, pair)
    verify()
