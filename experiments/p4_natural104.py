"""Run and recount the passive P4 census."""

import json
import lzma
import subprocess
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

FIRST = 767001
SEEDS = range(FIRST, FIRST + 128)
TESTS = list(product(SEEDS[::32], (1, 10, 22, 32)))
FIELDS = "asym near pair low low_asym pair_asym".split()
PAIRS = {(53, 51), (51, 53), (52, 52)}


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
            "experiments/p4_natural104.c",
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
    totals = Counter()
    seeds = {}
    positions = {}
    low = Counter()

    def add(k, label, n, i, num=1):
        key = k, label
        totals[key] += num
        if num:
            seeds.setdefault(key, set()).add(n)
            positions.setdefault(key, set()).add(i)

    for k, label in product(range(2), ["P", "wide"]):
        for suffix in ("", "_asym", "_near", "_pair", "_near_pair", "_32_pair"):
            totals[k, label + suffix] = 0
    for line in raw.splitlines():
        if line.startswith(b"T,"):
            continue
        n, d, i, *values = map(int, line.split(b",")[1:])
        if line.startswith(b"C,"):
            k, *counts = values
            check(next(grid) == (n, d, i, k), "order")
            check(
                counts[3:5] == [low.pop((k, flag), 0) for flag in range(2)],
                "low census",
            )
            for label, num in zip(FIELDS, counts, strict=True):
                add(k, label, n, i, num)
            continue
        t, x, q, e, r, w, u, g, h, y, take, death = values
        check(e in (3, 4), "energy")
        pair = (g, h) in PAIRS
        near = w in (31, 33)
        for k in range(1 + int(t == 23)):
            low[k, 0] += 1
            low[k, 1] += int(w != 32)
            for label, match in [
                ("P", x == u == 0 and q == 103 and e == 4 and r == 64),
                ("wide", x == u == 0 and 100 <= q <= 103 and r >= 4),
            ]:
                if not match:
                    continue
                add(k, label, n, i)
                for suffix, cond in [
                    ("asym", w != 32),
                    ("near", near),
                    ("pair", pair),
                    ("near_pair", near and pair),
                    ("32_pair", w == 32 and pair),
                ]:
                    if cond:
                        add(k, label + "_" + suffix, n, i)
                if pair:
                    predicted = (w * g + (64 - w) * h) // 128 - 25
                    check(y == predicted, "signal")
                    add(k, f"{label}_{w}_{g}_{h}", n, i)
                    outcome = (
                        "censored"
                        if t == 512
                        else "next"
                        if death == t + 1
                        else "later"
                        if death
                        else "alive"
                    )
                    add(k, f"{label}_{outcome}", n, i)
                    if t < 512:
                        check(take == 4 * y, "uptake")
    check(next(grid, None) is None and not low, "coverage")
    out.mkdir(parents=True, exist_ok=True)
    with (out / "summary.csv").open("w", newline="") as fp:
        print("ticks,metric,count,seeds,positions", file=fp)
        for key, num in sorted(totals.items()):
            k, label = key
            pos = " ".join(map(str, sorted(positions.get(key, ()))))
            print(
                "23" if k else "all",
                label,
                num,
                len(seeds.get(key, ())),
                pos,
                sep=",",
                file=fp,
            )


if __name__ == "__main__":
    path = Path(sys.argv[1])
    if len(sys.argv) == 2:
        path = collect(path)
        analyze(path, path)
    else:
        analyze(path, Path(sys.argv[2]))
