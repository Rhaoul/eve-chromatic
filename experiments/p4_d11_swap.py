"""Replay the three P4 delay-11 arms from the archived cut."""

import json
import lzma
import sys
from pathlib import Path
from distance import twice
from p4_d11 import cohort, LIVE, SIZE
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

SOURCE = "8e88f32285452857f246bae5149e6f9877713b490c2fa6c00bda19cdb84a8877"
ARMS = (0, 33, 34)
WIDTH = 500 * 180


def archive():
    root = Path("docs/reports/data/p4_d11")
    raw = lzma.decompress((root / "runs.bin.xz").read_bytes())
    seeds = json.loads((root / "parity.json").read_text())["seeds"]
    check(digest(raw) == SOURCE and seeds == list(cohort()), "archive")
    return {n: raw[j * SIZE : (j + 1) * SIZE] for j, n in enumerate(seeds)}


def collect(root):
    verify()
    old = archive()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=774001)
    jobs = [f"{n} " + b[272 * 180 : 272 * 180 + 148].hex() for n, b in old.items()]
    lines = twice(root, "p4_d11_swap", jobs)
    raw = bytes.fromhex("".join(lines))
    tests = []
    for n in (*LIVE, 774001, 774128):
        tests.append(parity((root, n, "P", 4, 11, 0 if n in LIVE else 23)))
        data = (root / f"{n}-P-4-11.bin").read_bytes()
        check(
            data[:-296] == b"".join(old[n][i : i + 148] for i in range(180, SIZE, 180)),
            "SM83",
        )
    verify()
    out = root / "analysis"
    out.mkdir()
    (out / "runs.bin.xz").write_bytes(lzma.compress(raw, preset=3))
    (out / "parity.json").write_text(
        json.dumps(
            dict(
                source=SOURCE,
                sha256=digest(raw),
                seeds=list(old),
                arms=ARMS,
                tests=tests,
            ),
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    collect(Path(sys.argv[1]))
