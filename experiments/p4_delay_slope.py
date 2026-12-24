"""Run and recount the P4 silent-cut delay sweep."""

import json
import lzma
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from itertools import product
from pathlib import Path

from time_space import STABLE_CODES, check, compile_test, digest, parity, verify


FIRST = 775001


def collect(root):
    first = FIRST
    tests_expected = list(product(range(first, first + 64, 16), (1, 11, 22, 32)))
    verify()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=first)
    exe = root / "census.exe"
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
            root,
            "-I",
            "experiments",
            "experiments/p4_delay_slope.c",
            "-o",
            exe,
        ],
        check=True,
    )

    def lot(i):
        cmd = [exe, str(i)]
        raw = subprocess.check_output(cmd)
        check(raw == subprocess.check_output(cmd), "repeat")
        print("lot", i, "OK", flush=True)
        return raw.replace(b"\r\n", b"\n")

    with ThreadPoolExecutor(8) as pool:
        raw = b"".join(pool.map(lot, range(8)))
    jobs = {}
    for line in raw.splitlines():
        if line.startswith(b"T,"):
            _, n, d, death, data = line.split(b",")
            jobs[root, int(n), "P", 4, int(d), int(death)] = bytes.fromhex(
                data.decode()
            )
    check([(j[1], j[4]) for j in jobs] == tests_expected, "controls")
    with ProcessPoolExecutor(4) as pool:
        tests = list(pool.map(parity, jobs))
    for job, z in zip(jobs, tests, strict=True):
        _, n, _, _, d, _ = job
        data = (root / f"{n}-P-4-{d}.bin").read_bytes()
        check(
            digest(data) == z["sha256"] and data[-515 * 148 : -2 * 148] == jobs[job],
            "SM83",
        )
    verify()
    out = root / "analysis"
    out.mkdir()
    (out / "scan.txt.xz").write_bytes(lzma.compress(raw, preset=1))
    (out / "parity.json").write_text(
        json.dumps(dict(sha256=digest(raw), tests=tests), indent=2) + "\n"
    )
    return out


if __name__ == "__main__":
    collect(Path(sys.argv[1]))
