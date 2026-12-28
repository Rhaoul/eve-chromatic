"""Reciprocal X4-only exchange at the J boundary after tick 1142."""

import lzma
import sys
from pathlib import Path
from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_j_161_162 import PAIR, SWEEP
from p4_j_e4_1491 import LEVELS
from p4_q34_grid import history
from p4_x4_1139 import WIDTH, match
from time_space import STABLE_CODES, check, compile_test, digest, verify

CUT = 3 * 180
SIZE = WIDTH - CUT


def collect(root):
    raw = history("p4_j_e4_1491", SWEEP)
    base = {
        e: raw[LEVELS.index(e) * WIDTH : (LEVELS.index(e) + 1) * WIDTH] for e in PAIR
    }
    states = {e: p[CUT - 180 : CUT - 32] for e, p in base.items()}
    check(
        [tuple(s[16:19]) for s in states.values()] == [(14, 205, 167), (15, 205, 168)],
        "cut",
    )
    check(
        [i for i in range(148) if states[161][i] != states[162][i]] == [16, 18], "pair"
    )
    jobs = {}
    for swap in (False, True):
        for e, s in states.items():
            pre = bytearray(s)
            if swap:
                pre[16] = states[323 - e][16]
            check(
                [i for i in range(148) if pre[i] != s[i]] == ([16] if swap else []),
                "swap",
            )
            jobs[e, swap] = bytes(pre)
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    lines = twice(root, "p4_cell4_1133", ["0 0 " + s.hex() for s in jobs.values()])
    paths = {}
    for key, line in zip(jobs, lines, strict=True):
        e, swap = key
        pre = jobs[key]
        path = bytes.fromhex(line)[:SIZE]
        check(len(path) == SIZE and (swap or path == base[e][CUT:]), "control")
        for i in range(0, SIZE, 180):
            row = path[i : i + 180]
            check(
                row[144:148] == base[e][CUT + i + 144 : CUT + i + 148]
                and row[152] == 0,
                "rng/input",
            )
            for c in range(16):
                transition(pre, row, c, 0)
            pre = row
        paths[key] = path
    return paths


def analyze(root, paths):
    out = root / "analysis"
    out.mkdir()
    raw = b"".join(paths.values())
    (out / "runs.xz").write_bytes(lzma.compress(raw))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    ticks, points, summary = [], [], []
    series = {}
    for (e, swap), p in paths.items():
        fields = dict(
            X4=p[16::180],
            E4=p[18::180],
            uptake4=p[168::180],
            Q5=p[21::180],
            X8=p[32::180],
        )
        fields["silence"] = bytes(x == 0 for x in fields["X4"])
        fields["bit"] = bytes(x >= 84 for x in fields["X8"])
        series[e, swap] = fields
        for i in range(SIZE // 180):
            ticks.append(
                dict(
                    receiver=e,
                    swap=int(swap),
                    tick=1143 + i,
                    **{k: v[i] for k, v in fields.items()},
                )
            )
    tests = [
        (1145, "X4", 0, 1),
        (1145, "silence", 1, 0),
        (1146, "uptake4", 0, 4),
        (1146, "Q5", 66, 67),
        (1491, "X8", 83, 84),
        (1491, "bit", 0, 1),
    ]
    for t, name, a, b in tests:
        i = t - 1143
        check([series[e, False][name][i] for e in PAIR] == [a, b], "reference")
        for e in PAIR:
            x = series[e, True][name][i]
            d = series[323 - e, False][name][i]
            r = series[e, False][name][i]
            points.append(
                dict(
                    tick=t,
                    metric=name,
                    receiver=e,
                    donor=323 - e,
                    observed=x,
                    target=d,
                    baseline=r,
                    result=match(x, d, r),
                )
            )
    for e in PAIR:
        for name in ("X8", "bit"):
            values = series[e, True][name]
            for ref in PAIR:
                dates = [
                    t
                    for t, (a, b) in enumerate(
                        zip(values, series[ref, False][name]), 1143
                    )
                    if a != b
                ]
                summary.append(
                    dict(
                        receiver=e,
                        metric=name,
                        reference=ref,
                        count=len(dates),
                        first=min(dates, default=None),
                        last=max(dates, default=None),
                    )
                )
    save(out, "ticks.csv", ticks)
    save(out, "checkpoints.csv", points)
    save(out, "summary.csv", summary)


if __name__ == "__main__":
    verify()
    folder = Path(sys.argv[1])
    analyze(folder, collect(folder))
    verify()
