"""Frozen P4 grid, complete trajectories on the host and natural controls in PyBoy."""

import json
import lzma
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

from distance import twice
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

FIRST = 762001


def grid():
    return product(range(FIRST, FIRST + 1024), range(1, 33))


def main(out):
    verify()
    out.mkdir(parents=True)
    compile_test(out, STABLE_CODES, crossed=True, abc_first=FIRST)
    lines = twice(out, "p4_grid", [f"{n} {d}" for n, d in grid()])
    print("Repeated grid verified", flush=True)
    jobs = {}
    for line, (n, d) in zip(lines, grid(), strict=True):
        sn, sd, death, pre, *fields = line.split()
        check(
            (int(sn), int(sd)) == (n, d) and len(fields) == 22 and len(pre) == 296,
            "order",
        )
        if (n - FIRST) % 64 == 0 and d in (1, 21, 22, 32):
            jobs[out, n, "P", 4, d, int(death)] = bytes.fromhex(pre)
    check(len(jobs) == 64, "coverage")
    with ProcessPoolExecutor(6) as pool:
        tests = list(pool.map(parity, jobs))
    for job, z in zip(jobs, tests, strict=True):
        _, n, _, _, d, _ = job
        data = (out / f"{n}-P-4-{d}.bin").read_bytes()
        check(
            digest(data) == z["sha256"] and data[280 * 148 : 281 * 148] == jobs[job],
            "SM83 cut",
        )
    verify()
    dest = out / "analysis"
    dest.mkdir()
    raw = ("\n".join(lines) + "\n").encode()
    (dest / "runs.txt.xz").write_bytes(lzma.compress(raw, preset=3))
    meta = dict(native_sha256=digest(raw), tests=tests)
    (dest / "parity.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
