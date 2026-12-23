"""Run and recount the P4 reflection audit."""

import json
import lzma
import subprocess
import sys
import csv
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

FIRST = 768001
SEEDS = range(FIRST, FIRST + 128)
TESTS = list(product(SEEDS[::32], (1, 10, 22, 32)))


def collect(root):
    verify()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=FIRST)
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
            "experiments/p4_mirror.c",
            "-o",
            exe,
        ],
        check=True,
    )
    raw = subprocess.check_output([exe])
    check(raw == subprocess.check_output([exe]), "repeat")
    raw = raw.replace(b"\r\n", b"\n")
    jobs = {}
    for line in raw.splitlines():
        if line.startswith(b"T,"):
            _, n, d, death, data = line.split(b",")
            jobs[root, int(n), "P", 4, int(d), int(death)] = bytes.fromhex(
                data.decode()
            )
    check([(j[1], j[4]) for j in jobs] == TESTS, "controls")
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
    (out / "scan.txt.xz").write_bytes(lzma.compress(raw, preset=3))
    (out / "parity.json").write_text(
        json.dumps(dict(sha256=digest(raw), tests=tests), indent=2) + "\n"
    )
    return out


def analyze(root, out):
    raw = lzma.decompress((root / "scan.txt.xz").read_bytes())
    check(
        digest(raw) == json.loads((root / "parity.json").read_text())["sha256"],
        "archive",
    )
    grid = product(SEEDS, range(1, 33), range(16), range(2))
    names = ["low", "asym", "both"]
    stats = {}
    failures = []
    audits = []
    for line in raw.splitlines():
        if line.startswith(b"T,"):
            continue
        if line.startswith(b"E,"):
            failures.append(line.decode())
            continue
        if line.startswith(b"M,"):
            audits.append(list(map(int, line.split(b",")[1:])))
            continue
        n, d, i, k, *v = map(int, line.split(b",")[1:])
        check(next(grid) == (n, d, i, k), "order")
        check(0 <= v[2] <= min(v[:2]) and max(v[:2]) <= (1 if k else 512), "counts")
        check((v[4] == 256) == (v[1] == 0) and 0 <= v[3] <= v[4] <= 256, "minimum")
        counts, seeds, mins = stats.setdefault(
            (k, i), ([0] * 3, [set() for _ in names], [256, 256])
        )
        for j in range(3):
            counts[j] += v[j]
            if v[j]:
                seeds[j].add(n)
        for j in range(2):
            mins[j] = min(mins[j], v[j + 3])
    check(
        next(grid, None) is None
        and len(audits) == 1
        and audits[0][0] == len(SEEDS) * (261 + 32 * 512),
        "coverage",
    )
    print("states and mismatches", audits, failures)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "positions.csv").open("w", newline="") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow(
            [
                "ticks",
                "position",
                *names,
                *[s + "_seeds" for s in names],
                "min_energy",
                "min_asym",
            ]
        )
        for (k, i), (counts, seeds, mins) in sorted(stats.items()):
            writer.writerow(
                [
                    "23" if k else "all",
                    i,
                    *counts,
                    *map(len, seeds),
                    mins[0],
                    mins[1] if mins[1] < 256 else None,
                ]
            )
    check(
        not failures and audits[0][1:] == [0] * 7,
        "reflection violated, inspect E records",
    )


if __name__ == "__main__":
    path = Path(sys.argv[1])
    if len(sys.argv) == 2:
        path = collect(path)
        analyze(path, path)
    else:
        analyze(path, Path(sys.argv[2]))
