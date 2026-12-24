"""Collect tickwise P4 triplets and check intact references in PyBoy."""

import json
import lzma
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
from distance import twice
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

SOURCE = "c62f2fa16324cdb98b983bf919e2bb0692dc44e2593c65ffb654193ebb804d06"
SEEDS = [776000 + i for i in (1, 4, 9, 26, 46, 47, 51, 54, 59, 60, 63, 64)]
ENERGIES = (3, 4, 5)
REF = 513 * 148
WIDTH = 496 * 180
SIZE = REF + 3 * WIDTH


def archived():
    raw = lzma.decompress(
        Path("docs/reports/data/p4_pre_pulse/scan.txt.xz").read_bytes()
    )
    check(digest(raw) == SOURCE, "source")
    cases = {}
    for line in raw.splitlines():
        if line.startswith(b"L,") and b",16,16," in line:
            n, d, c, e, *values = map(int, line.split(b",")[1:])
            if d == c == 16 and e in ENERGIES:
                cases[n, e] = values
    check(
        [
            n
            for n in range(776001, 776065)
            if tuple(cases[n, e][2] for e in ENERGIES) == (0, 22, 0)
        ]
        == SEEDS,
        "cohort",
    )
    return {(n, e): cases[n, e] for n, e in product(SEEDS, ENERGIES)}


def collect(root):
    verify()
    archived()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=776001)
    lines = twice(root, "p4_d16", list(map(str, SEEDS)))
    blobs = [bytes.fromhex(line) for line in lines]
    check(all(len(b) == SIZE for b in blobs), "layout")
    jobs = [(root, n, "P", 4, 16, 0) for n in SEEDS]
    with ProcessPoolExecutor(4) as pool:
        tests = list(pool.map(parity, jobs))
    for n, b in zip(SEEDS, blobs, strict=True):
        data = (root / f"{n}-P-4-16.bin").read_bytes()
        check(data[-515 * 148 : -2 * 148] == b[:REF], "SM83")
    verify()
    raw = b"".join(blobs)
    out = root / "analysis"
    out.mkdir()
    (out / "runs.bin.xz").write_bytes(lzma.compress(raw, preset=3))
    (out / "parity.json").write_text(
        json.dumps(
            dict(source=SOURCE, sha256=digest(raw), seeds=SEEDS, tests=tests), indent=2
        )
        + "\n"
    )


if __name__ == "__main__":
    collect(Path(sys.argv[1]))
