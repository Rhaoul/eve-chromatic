"""Cross one receiver weight edit with equal-sum reads at tick 23."""

import json
import lzma
import sys
from itertools import combinations
from pathlib import Path

from cell_stability_summary import save
from distance import twice
from p4_203 import transition, archived
from p4_mobile import FIRST
from p4_sum104 import sources, compare, PAIRS, SIZE, TICKS
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

SOURCE = "1e8c1c0a15947396c2e975fcd4ffcee222c4ccbea513dfef48d276ce437dd107"
ARMS = {k: v for k, v in PAIRS.items() if v}


def follow(name, w, arm, pre, buf, ticks):
    pair = ARMS[arm]
    prev = bytearray(pre)
    prev[3] = w
    death = uptake = shift = revival = 0
    key = dict(history=name, w=w, arm=arm)
    for t in TICKS:
        row = buf[(t - 23) * 180 : (t - 22) * 180]
        reads = bytearray(prev)
        if t == 23:
            reads[60], reads[4] = pair
        item = transition(reads, row, 0, 0)
        for i in range(1, 16):
            transition(prev, row, i, 0)
        ticks.append(dict(**key, tick=t, **item))
        if t == 23:
            diffusion = item["diffusion"]
        if not death and row[0] == row[2] == 0:
            death = t
        if death and not revival and (row[0] or row[2]):
            revival = t
        if not uptake and row[164]:
            uptake = t
        if not shift and row[3] != w:
            shift = t
        prev = row
    low = (w, arm) in {(31, "53-51"), (33, "51-53")}
    expected = (25, 0, 0, 24) if low else (26, 1, 4, 0)
    return dict(
        **key,
        diffusion23=diffusion,
        signal23=buf[0],
        uptake24=buf[344],
        first_uptake=uptake,
        death=death,
        revival=revival,
        first_shift=shift,
        signal512=prev[0],
        energy512=prev[2],
        weight512=prev[3],
        exception=int(
            (diffusion, buf[0], buf[344], death) != expected or bool(revival)
        ),
    )


def analyze(raw, old, out):
    ref = lzma.decompress(Path("docs/reports/data/p4_sum104/runs.bin.xz").read_bytes())
    check(digest(ref) == SOURCE and len(raw) == 36 * SIZE, "archive layout")
    outcomes, ticks, checks = [], [], []
    for i, (name, (pre, _)) in enumerate(old.items()):
        check(list(pre[:4]) == [0, 103, 4, 32] and pre[64] == 64, "central state")
        for w in range(31, 34):
            traces = {}
            for arm in ARMS:
                pos = len(outcomes) * SIZE
                buf = traces[arm] = raw[pos : pos + SIZE]
                if w == 32:
                    j = (i * len(PAIRS) + list(PAIRS).index(arm)) * SIZE
                    check(buf == ref[j : j + SIZE], "weight 32 control")
                outcomes.append(follow(name, w, arm, pre, buf, ticks))
            for a, b in combinations(ARMS, 2):
                checks.append(
                    dict(history=name, w=w, **compare(a, b, traces[a], traces[b]))
                )
    save(out, "outcomes.csv", outcomes)
    save(out, "ticks.csv", ticks)
    save(out, "comparisons.csv", checks)


def main(root, out):
    old = sources()
    if out is None:
        verify()
        root.mkdir(parents=True)
        compile_test(root, STABLE_CODES, crossed=True, abc_first=FIRST)
        lines = twice(root, "p4_cross104", [pre.hex() for pre, _ in old.values()])
        raw = bytes.fromhex("".join(lines))
        natural, _, _ = archived()
        test = parity((root, FIRST, "P", 4, 1, natural))
        check(
            test["sha256"]
            == json.loads(Path("docs/reports/data/p4_sum104/parity.json").read_text())[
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
