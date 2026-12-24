"""Cross the energy of cell zero with both archived post-14 backgrounds."""

import json
import lzma
import sys
from pathlib import Path
from distance import twice
from p4_d11 import LIVE, SIZE
from p4_d11_swap import archive as natural, WIDTH as OLD_WIDTH
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

SOURCE = "d304d72f9401e5d7bdeaccd8347261817e2862a92ce1a7ccfd94beb619fcae38"
ARMS = [(base, e) for base in (33, 34) for e in (18, 22)]
WIDTH = 498 * 180


def backgrounds(seeds):
    root = Path("docs/reports/data/p4_d11_swap")
    raw = lzma.decompress((root / "runs.bin.xz").read_bytes())
    meta = json.loads((root / "parity.json").read_text())
    check(
        digest(raw) == SOURCE
        and meta["seeds"] == list(seeds)
        and meta["arms"] == [0, 33, 34],
        "source",
    )
    result = {}
    for j, n in enumerate(seeds):
        for k, base in enumerate((33, 34), 1):
            pos = (3 * j + k) * OLD_WIDTH
            result[n, base] = (
                raw[pos + 180 : pos + 328],
                raw[pos + 360 : pos + OLD_WIDTH],
            )
    return result


def collect(root):
    verify()
    old = natural()
    states = backgrounds(old)
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=774001)
    jobs = [f"{n} " + " ".join(states[n, b][0].hex() for b in (33, 34)) for n in old]
    lines = twice(root, "p4_d11_energy", jobs)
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
