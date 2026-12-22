"""Audit pair counts by grouping equal suffixes rather than scanning pairs."""

import csv
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from depth_summary import read_block, check, HORIZONS, save


def audit(root):
    meta = json.loads((root / "parity.json").read_text())
    with (root / "conflicts.csv").open() as f:
        conflicts = {
            (int(r["seed"]), r["case"], int(r["d"]), int(r["s"])): r
            for r in csv.DictReader(f)
        }
    with (root / "horizons.csv").open() as f:
        horizons = {(r["mode"], int(r["horizon"])): r for r in csv.DictReader(f)}
    records = []
    positives = Counter()
    negatives = Counter()
    for i, m in enumerate(meta, 1):
        for seed, case, d, prefix, stream in read_block(root, i, m):
            past = bytearray(prefix)
            for s, (now, v, _, _, n, j, u, w) in enumerate(stream, 1):
                y = bool(n) != bool(j) and bool(u) == bool(j) and bool(w) == bool(n)
                weight, left, right = past[-3:]
                state = now + bytes([(weight * left + (64 - weight) * right) >> 6, v])
                (positives if y else negatives)[state] += 1
                key = seed, case, d, s
                if key in conflicts:
                    r = conflicts[key]
                    check(
                        y == bool(int(r["label"])) and state.hex() == r["state"],
                        "state",
                    )
                    records.append((state, bytes(past), int(y), key, (n, j, u, w)))
                past.extend(now)
    check(len(records) == len(conflicts), "positions")
    for width in (7, 9):
        name = f"K{width}"
        p, q = Counter(), Counter()
        for src, dst in ((positives, p), (negatives, q)):
            for st, count in src.items():
                dst[st[:width]] += count
        check(
            sum(p[k] * q[k] for k in p) == int(horizons[name, 0]["equal"]), "all pairs"
        )
        for h in HORIZONS:
            bins = [Counter(), Counter()]
            byseed = [Counter(), Counter()]
            for st, past, y, key, _ in records:
                if len(past) < 7 * h:
                    continue
                suffix = (st[:width], past[len(past) - 7 * h :])
                bins[y][suffix] += 1
                byseed[y][suffix, key[0]] += 1
            counts = [sum(a[k] * b[k] for k in a) for a, b in (bins, byseed)]
            check(int(horizons[name, h]["equal"]) == counts[0], "equal suffixes")
            check(
                int(horizons[name + "_other", h]["equal"]) == counts[0] - counts[1],
                "distinct seeds",
            )
        same = defaultdict(lambda: [[], []])
        for st, past, y, key, outcomes in records:
            same[st[:width], past][y].append((key, outcomes))
        rows = []
        for (st, past), (neg, pos) in same.items():
            for a, x in pos:
                for b, z in neg:
                    rows.append(
                        dict(
                            state=st.hex(),
                            length=len(past) // 7,
                            positive=" ".join(map(str, a)),
                            negative=" ".join(map(str, b)),
                            pos_NJUV=" ".join(map(str, x)),
                            neg_NJUV=" ".join(map(str, z)),
                        )
                    )
        with (root / "pairs.csv").open() as f:
            censored = sum(
                int(r["pairs"])
                for r in csv.DictReader(f)
                if r["mode"] == name and int(r["censored"])
            )
        check(len(rows) == censored, "all censored pairs have equal-length histories")
        if rows:
            save(root, f"identical_{name}.csv", rows)
        print(name, len(rows), "complete matches, all horizons verified")


def replay(root):
    """Additional full substitution audit on the observed P4 ties."""
    exe = root.parent / "depth_replay.exe"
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
            root.parent,
            "-I",
            "experiments",
            "experiments/depth_replay.c",
            "-o",
            exe,
        ],
        check=True,
    )
    with (root / "identical_K7.csv").open() as fp:
        rows = list(csv.DictReader(fp))
    expected = {}
    for r in rows:
        expected[r["positive"]] = r["pos_NJUV"]
        expected[r["negative"]] = r["neg_NJUV"]
    lines = subprocess.check_output(
        [exe], input="".join(k + "\n" for k in expected), text=True
    ).splitlines()
    result = []
    for (key, outcomes), line in zip(expected.items(), lines, strict=True):
        data = line.split()
        check(" ".join(data[:4]) == outcomes, "unshortened substitutions")
        result.append(
            dict(
                trial=key,
                NJUV=outcomes,
                left=data[4],
                right=data[5],
                tape_left=data[6],
                tape_right=data[7],
            )
        )
    save(root, "replay.csv", result)


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
    if sys.argv[2:] == ["--replay"]:
        replay(Path(sys.argv[1]))
