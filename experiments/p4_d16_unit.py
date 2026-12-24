"""Collect paired fixed charges and check intact P4 in PyBoy."""

import json
import lzma
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
from distance import twice
from p4_d16_charge import SEEDS, SPAN, archive
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

SOURCE = "36edc41959893f988175638184eff351ef704d8ac77bd01877b1274ff6d61e27"
ARMS = list(product((3, 4), (107, 108)))


def collect(root):
    verify()
    refs, states = archive()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=776001)
    jobs = [f"{n} " + " ".join(states[n, k][0].hex() for k in (3, 4)) for n in SEEDS]
    lines = twice(root, "p4_d16_unit", jobs)
    check(all(len(line) == 8 * SPAN for line in lines), "layout")
    raw = bytes.fromhex("".join(lines))
    with ProcessPoolExecutor(4) as pool:
        tests = list(pool.map(parity, [(root, n, "P", 4, 16, 0) for n in SEEDS]))
    for n in SEEDS:
        data = (root / f"{n}-P-4-16.bin").read_bytes()
        check(data[-515 * 148 : -2 * 148] == refs[n], "SM83")
    verify()
    out = root / "analysis"
    out.mkdir()
    (out / "runs.bin.xz").write_bytes(lzma.compress(raw, preset=3))
    (out / "parity.json").write_text(
        json.dumps(
            dict(
                source=SOURCE, sha256=digest(raw), seeds=SEEDS, arms=ARMS, tests=tests
            ),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    collect(Path(sys.argv[1]))
