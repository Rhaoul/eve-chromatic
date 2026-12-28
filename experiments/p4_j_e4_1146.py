"""Reciprocal E4-only exchange at the J boundary after tick 1146."""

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

CUT = 7 * 180
SIZE = WIDTH - CUT


def collect(root):
    raw = history("p4_j_e4_1491", SWEEP)
    base = {
        e: raw[LEVELS.index(e) * WIDTH : (LEVELS.index(e) + 1) * WIDTH] for e in PAIR
    }
    states = {e: p[CUT - 180 : CUT - 32] for e, p in base.items()}
    check(
        [tuple(s[j] for j in (16, 18, 20, 21, 68)) for s in states.values()]
        == [(1, 171, 55, 66, 18), (3, 176, 56, 67, 14)],
        "cut",
    )
    check(
        [i for i in range(148) if states[161][i] != states[162][i]]
        == [16, 18, 20, 21, 68],
        "pair",
    )
    jobs = {}
    for swap in (False, True):
        for e, s in states.items():
            pre = bytearray(s)
            if swap:
                pre[18] = states[323 - e][18]
            check(
                [i for i in range(148) if pre[i] != s[i]] == ([18] if swap else []),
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
    ticks, summary = [], []
    signals = {key: p[32::180] for key, p in paths.items()}
    bits = {key: bytes(x >= 84 for x in seq) for key, seq in signals.items()}
    at = 1491 - 1147
    check([signals[e, False][at] for e in PAIR] == [83, 84], "1491")
    for metric, series, expected in (("X8", signals, 30), ("bit", bits, 1)):
        for e in PAIR:
            other = 323 - e
            x, d, r = series[e, True], series[other, False], series[e, False]
            record = dict(
                metric=metric,
                receiver=e,
                donor=other,
                observed=x[at],
                target=d[at],
                baseline=r[at],
                result=match(x[at], d[at], r[at]),
            )
            dates = {
                name: []
                for name in (
                    "vs_donor",
                    "vs_receiver",
                    "donor_only",
                    "receiver_only",
                    "third",
                    "new",
                )
            }
            for t, (value, target, baseline) in enumerate(
                zip(x, d, r, strict=True), 1147
            ):
                category = match(value, target, baseline)
                if value != target:
                    dates["vs_donor"].append(t)
                if value != baseline:
                    dates["vs_receiver"].append(t)
                if target != baseline:
                    dates[
                        {
                            "donor": "donor_only",
                            "receiver": "receiver_only",
                            "other": "third",
                        }[category]
                    ].append(t)
                elif value != target:
                    dates["new"].append(t)
                ticks.append(
                    dict(
                        metric=metric,
                        receiver=e,
                        donor=other,
                        tick=t,
                        observed=value,
                        target=target,
                        baseline=baseline,
                        result=category,
                    )
                )
            check(
                sum(len(dates[k]) for k in ("donor_only", "receiver_only", "third"))
                == expected,
                "reference gaps",
            )
            for name, events in dates.items():
                record[name + "_count"] = len(events)
                record[name + "_first"] = min(events, default=None)
                record[name + "_last"] = max(events, default=None)
            summary.append(record)
    save(out, "summary.csv", summary)
    save(out, "ticks.csv", ticks)


if __name__ == "__main__":
    verify()
    folder = Path(sys.argv[1])
    analyze(folder, collect(folder))
    verify()
