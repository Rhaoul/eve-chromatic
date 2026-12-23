"""Acquire independent P4 sweeps with native replays and natural PyBoy controls."""

import json
import lzma
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from itertools import product
from pathlib import Path

from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

FIRST = 764001
TICKS = range(16, 27)
DELAYS = (3, 10, 21, 32)


def grid(lot):
    first = FIRST + 16 * lot
    return product(range(first, first + 16), range(1, 33), TICKS)


def run(out, lot):
    raw = subprocess.check_output([out / "mobile.exe", str(lot)]).replace(
        b"\r\n", b"\n"
    )
    controls = {}
    for line, (n, d, t) in zip(raw.splitlines(), grid(lot), strict=True):
        sn, sd, st, N, pre, values = line.split()
        check(
            (int(sn), int(sd), int(st)) == (n, d, t)
            and len(pre) == 296
            and len(values) == 1280,
            "grid",
        )
        if n == FIRST + 16 * lot and d in DELAYS:
            controls.setdefault((out, n, "P", 4, d, int(N)), []).append(
                bytes.fromhex(pre.decode())
            )
    check(len(controls) == 4, "controls")
    (out / "analysis" / f"{lot + 1:02d}.txt.xz").write_bytes(
        lzma.compress(raw, preset=2)
    )
    print("verified lot", lot + 1, flush=True)
    return digest(raw), controls


def main(out):
    verify()
    out.mkdir(parents=True)
    dest = out / "analysis"
    dest.mkdir()
    compile_test(out, STABLE_CODES, crossed=True, abc_first=FIRST)
    subprocess.run(
        [
            "gcc",
            "-std=c99",
            "-Wall",
            "-Wextra",
            "-pedantic",
            "-Werror",
            "-O2",
            "-I",
            out,
            "-I",
            "experiments",
            "experiments/p4_mobile.c",
            "-o",
            out / "mobile.exe",
        ],
        check=True,
    )
    jobs = {}
    hashes = []
    with ThreadPoolExecutor(8) as pool:
        for sha, controls in pool.map(lambda lot: run(out, lot), range(8)):
            hashes.append(sha)
            jobs.update(controls)
    check(len(jobs) == 32, "coverage")
    with ProcessPoolExecutor(6) as pool:
        tests = list(pool.map(parity, jobs))
    for job, z in zip(jobs, tests, strict=True):
        _, n, _, _, d, _ = job
        data = (out / f"{n}-P-4-{d}.bin").read_bytes()
        check(
            digest(data) == z["sha256"]
            and data[274 * 148 : 285 * 148] == b"".join(jobs[job]),
            "SM83 cuts",
        )
    verify()
    (dest / "parity.json").write_text(
        json.dumps(dict(hashes=hashes, tests=tests), indent=2) + "\n"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
