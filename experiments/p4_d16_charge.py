"""Cross the two archived charges within each seed."""

import json
import lzma
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
from distance import twice
from p4_d16 import SEEDS, REF, SIZE, WIDTH
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

SOURCE = "d4f31351c0ed13209acd925bf17ba8948dfb348126d16a971a762eb57dc7011d"
ARMS = list(product((3, 4), repeat=2))
SPAN = 492 * 180


def archive():
    path = Path("docs/reports/data/p4_d16")
    raw = lzma.decompress((path / "runs.bin.xz").read_bytes())
    check(
        digest(raw) == SOURCE
        and json.loads((path / "parity.json").read_text())["seeds"] == SEEDS,
        "archive",
    )
    refs, states = {}, {}
    for i, n in enumerate(SEEDS):
        b = raw[i * SIZE : (i + 1) * SIZE]
        refs[n] = b[:REF]
        for base in (3, 4):
            j = REF + (base - 3) * WIDTH + 3 * 180
            states[n, base] = (b[j : j + 148], b[j + 180 : j + 180 + SPAN])
    return refs, states


def collect(root):
    verify()
    refs, states = archive()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=776001)
    jobs = [f"{n} " + " ".join(states[n, k][0].hex() for k in (3, 4)) for n in SEEDS]
    lines = twice(root, "p4_d16_charge", jobs)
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
