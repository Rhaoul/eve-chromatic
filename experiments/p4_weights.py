"""Cross the two differing weight bytes at the end of P4 tick 19."""

import json
import lzma
import sys
from itertools import product
from pathlib import Path

from cell_stability_summary import save
from distance import twice
from p4_203 import transition, archived
from p4_mobile import FIRST
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

SOURCE = "8fb6d3aa2f31a108991b600257cfd52194b71298b47257daa97fecfa273ca28f"
MODES = ("control", "G", "D", "GD")
ARMS = tuple(product((203, 204), MODES))
TICKS = range(20, 513)
WIDTH = 148 + 180 * len(TICKS)


def analyze(raw, out):
    old = lzma.decompress(Path("docs/reports/data/p4_203/runs.bin.xz").read_bytes())
    check(digest(old) == SOURCE and raw[:148] == old[:148], "source and prefix")
    check(len(raw) == 148 + len(ARMS) * WIDTH, "length")
    blocks = {
        arm: raw[148 + i * WIDTH : 148 + (i + 1) * WIDTH] for i, arm in enumerate(ARMS)
    }
    for index, base in enumerate((203, 204), 1):
        offset = 148 + 180 * (497 * index + 3)
        check(
            blocks[base, "control"]
            == old[offset : offset + 148] + old[offset + 180 : offset + WIDTH + 32],
            "historical control",
        )
    check(len({b[:148] for b in blocks.values()}) == 4, "distinct cut states")
    rows = []
    deaths = {}
    local = {}
    for (base, mode), block in blocks.items():
        prev = block[:148]
        control = blocks[base, "control"][:148]
        changed = {i for i in range(148) if prev[i] != control[i]}
        check(
            changed == {i for side, i in (("G", 63), ("D", 7)) if side in mode},
            "edited offsets",
        )
        complement = MODES[3 - MODES.index(mode)]
        check(block == blocks[407 - base, complement], "complementary replay")
        first = 0
        for t in TICKS:
            start = 148 + 180 * (t - 20)
            row = block[start : start + 180]
            for i in range(16):
                measure = transition(prev, row, i, 0)
                if i == 0:
                    local[base, mode, t] = measure
                    rows.append(dict(receiver=base, swap=mode, tick=t, **measure))
            if first:
                check(row[0] == row[2] == 0, "absorbing")
            if not first and row[0] == row[2] == 0:
                first = t
            prev = row
        deaths[base, mode] = first
    results = []
    for (base, mode), block in blocks.items():
        death = deaths[base, mode]
        r = dict(
            receiver=base,
            swap=mode,
            left_cell_weight=block[63],
            right_cell_weight=block[7],
            death=death,
            alive512=int(not death),
            inverted=int(bool(death) != bool(deaths[base, "control"])),
            donor_outcome=int(bool(death) == bool(deaths[407 - base, "control"])),
            donor_trace=int(block == blocks[407 - base, "control"]),
        )
        for field in ("left", "right", "diffusion", "signal", "uptake", "energy"):
            r["first_" + field] = next(
                (
                    t
                    for t in TICKS
                    if local[base, mode, t][field] != local[base, "control", t][field]
                ),
                None,
            )
        r.update(x512=block[-180], energy512=block[-178])
        results.append(r)
    comparisons = []
    for base in (203, 204):
        for t in TICKS:
            i = 148 + 180 * (t - 20)
            a, b = (blocks[base, m][i : i + 148] for m in ("G", "D"))
            comparisons.append(
                dict(
                    receiver=base,
                    tick=t,
                    cell_equal=int(a[:4] == b[:4]),
                    pool_equal=int(a[64] == b[64]),
                    uptake_equal=int(
                        local[base, "G", t]["uptake"] == local[base, "D", t]["uptake"]
                    ),
                    different_bytes=sum(x != y for x, y in zip(a, b)),
                )
            )
    save(out, "ticks.csv", rows)
    save(out, "outcomes.csv", results)
    save(out, "singles.csv", comparisons)
    print(deaths)


def main(root, out):
    if out is None:
        verify()
        root.mkdir(parents=True)
        compile_test(root, STABLE_CODES, crossed=True, abc_first=FIRST)
        (line,) = twice(root, "p4_weights", [str(FIRST)])
        N, encoded = line.split()
        raw = bytes.fromhex(encoded)
        natural, pre, _ = archived()
        check(int(N) == natural and raw[:148] == pre, "natural")
        test = parity((root, FIRST, "P", 4, 1, natural))
        check(
            test["sha256"]
            == json.loads(Path("docs/reports/data/p4_203/parity.json").read_text())[
                "test"
            ]["sha256"],
            "SM83",
        )
        verify()
        out = root / "analysis"
        out.mkdir()
        analyze(raw, out)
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
        analyze(raw, out)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) == 3 else None)
