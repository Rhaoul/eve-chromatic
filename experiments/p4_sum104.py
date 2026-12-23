"""Equal-sum tick 23 interventions on the four distinct P4 weight histories."""

import json
import lzma
import sys
from itertools import combinations
from pathlib import Path

from cell_stability_summary import save
from distance import twice
from p4_203 import transition, archived
from p4_mobile import FIRST
from p4_weights import WIDTH
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

SOURCE = "89bfdc92502a97dd7a47446be35e583632ed72b22e13063b3e29d821c7fd36e3"
HISTORIES = {"203": 0, "203G": 1, "203D": 2, "204": 4}
PAIRS = {"control": None, "53-51": (53, 51), "51-53": (51, 53), "52-52": (52, 52)}
TICKS = range(23, 513)
SIZE = 180 * len(TICKS)


def sources():
    raw = lzma.decompress(Path("docs/reports/data/p4_weights/runs.bin.xz").read_bytes())
    check(digest(raw) == SOURCE, "weight archive")
    result = {}
    for name, i in HISTORIES.items():
        offset = 148 + i * WIDTH + 148 + 2 * 180
        result[name] = (
            raw[offset : offset + 148],
            raw[offset + 180 : offset + 180 + SIZE],
        )
    check(len({pre for pre, _ in result.values()}) == 4, "distinct cut states")
    return result


def compare(a, b, x, y):
    first = next(
        (
            t
            for t in TICKS
            if x[(t - 23) * 180 : (t - 22) * 180] != y[(t - 23) * 180 : (t - 22) * 180]
        ),
        None,
    )
    return dict(
        a=a,
        b=b,
        first_difference=first,
        identical=int(x == y),
        final_bytes_different=sum(i != j for i, j in zip(x[-180:-32], y[-180:-32])),
    )


def analyze(raw, old, out):
    check(len(raw) == len(old) * len(PAIRS) * SIZE, "layout")
    outcomes = []
    ticks = []
    traces = {}
    checks = []
    for name, (pre, control) in old.items():
        for arm, pair in PAIRS.items():
            pos = len(traces) * SIZE
            buf = traces[name, arm] = raw[pos : pos + SIZE]
            if not pair:
                check(buf == control, "historical trajectory")
            prev = pre
            death = uptake = 0
            for t in TICKS:
                row = buf[(t - 23) * 180 : (t - 22) * 180]
                # Only cell zero sees the substitute. Others read the original state.
                reads = bytearray(prev)
                if pair and t == 23:
                    reads[60], reads[4] = pair
                item = transition(reads, row, 0, 0)
                for i in range(1, 16):
                    transition(prev, row, i, 0)
                ticks.append(dict(history=name, arm=arm, tick=t, **item))
                if death:
                    check(row[0] == row[2] == 0, "absorbing")
                if not death and row[0] == row[2] == 0:
                    death = t
                if not uptake and row[164]:
                    uptake = t
                prev = row
            outcomes.append(
                dict(
                    history=name,
                    arm=arm,
                    left=pair[0] if pair else pre[60],
                    right=pair[1] if pair else pre[4],
                    signal23=buf[0],
                    uptake24=buf[344],
                    first_uptake=uptake,
                    death=death,
                    signal512=prev[0],
                    energy512=prev[2],
                )
            )
        for a, b in combinations(PAIRS, 2):
            checks.append(
                dict(history=name, **compare(a, b, traces[name, a], traces[name, b]))
            )
    between = [
        dict(arm=arm, **compare(a, b, traces[a, arm], traces[b, arm]))
        for arm in PAIRS
        for a, b in combinations(old, 2)
    ]
    save(out, "outcomes.csv", outcomes)
    save(out, "ticks.csv", ticks)
    save(out, "within.csv", checks)
    save(out, "between.csv", between)


def main(root, out):
    old = sources()
    if out is None:
        verify()
        root.mkdir(parents=True)
        compile_test(root, STABLE_CODES, crossed=True, abc_first=FIRST)
        lines = twice(root, "p4_sum104", [pre.hex() for pre, _ in old.values()])
        raw = bytes.fromhex("".join(lines))
        natural, _, _ = archived()
        test = parity((root, FIRST, "P", 4, 1, natural))
        check(
            test["sha256"]
            == json.loads(Path("docs/reports/data/p4_weights/parity.json").read_text())[
                "test"
            ]["sha256"],
            "SM83",
        )
        verify()
        out = root / "analysis"
        out.mkdir()
        analyze(raw, old, out)
        (out / "runs.bin.xz").write_bytes(lzma.compress(raw))
        meta = dict(source_sha256=SOURCE, native_sha256=digest(raw), test=test)
        (out / "parity.json").write_text(json.dumps(meta, indent=2) + "\n")
    else:
        raw = lzma.decompress((root / "runs.bin.xz").read_bytes())
        meta = json.loads((root / "parity.json").read_text())
        check(
            meta["native_sha256"] == digest(raw) and meta["source_sha256"] == SOURCE,
            "archive",
        )
        out.mkdir(parents=True, exist_ok=True)
        analyze(raw, old, out)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) == 3 else None)
