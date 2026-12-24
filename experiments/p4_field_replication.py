"""Frozen P4 transfer replication across independent seeds."""

import json
import lzma
import subprocess
import sys
import struct
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from cell_stability_summary import save
from time_space import STABLE_CODES, check, compile_test, digest, verify

SEEDS = range(780001, 780129)
ARMS = ("R0", "R1", "Q", "QE", "R2")


def collect(root):
    verify()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=780001)
    exe = root / "replication.exe"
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
            "experiments/p4_field_replication.c",
            "-o",
            exe,
        ],
        check=True,
    )

    def run(n):
        line = f"{n}\n".encode()
        raw = subprocess.check_output([exe], input=line)
        check(raw == subprocess.check_output([exe], input=line), "repeat")
        return b"".join(bytes.fromhex(r.decode()) for r in raw.splitlines())

    with ThreadPoolExecutor(8) as pool:
        blocks = list(pool.map(run, SEEDS))
    verify()
    out = root / "analysis"
    out.mkdir()
    raw = b"".join(blocks)
    (out / "runs.xz").write_bytes(lzma.compress(raw, preset=2))
    (out / "keys.json").write_text(
        json.dumps(dict(sha256=digest(raw), sizes=list(map(len, blocks)))) + "\n"
    )
    return out


def evaluate(key, blocks):
    src = [b[:148] for b in blocks[:2]]
    check(
        src[0][32:36] == src[1][32:36]
        and (src[0][:64] != src[1][:64]) == (key["status"] == 2),
        "selection",
    )
    if key["status"] == 4:
        check(src[0] == src[1], "control state")
    traces = []
    width = 2 * (448 - key["t"])
    for j, b in enumerate(blocks):
        a, h = divmod(j, 2)
        expected = bytearray(src[h])
        for i in (6, 7, 9, 10):
            fields = 4 if a and i in (7, 9) else 0
            indices = (
                range(4) if fields or a == 4 else {0: (), 1: (), 2: (1,), 3: (1, 2)}[a]
            )
            for k in indices:
                expected[4 * i + k] = src[1 - h][4 * i + k]
        check(
            b[:148] == expected and b[149 + width] == b[149] + 64, "transfer and probe"
        )
        traces.append((b[148:276:2], b[148 + width : 276 + width : 2]))
    for metric in ("bit", "signal"):

        def value(x):
            return int(x >= 84) if metric == "bit" else x

        resp = [
            tuple(value(y) - value(x) for x, y in zip(free, probe, strict=True))
            for free, probe in traces
        ]
        for j, arm in enumerate(ARMS):
            a, b = resp[2 * j : 2 * j + 2]
            if key["status"] == 4:
                check(a == b, "negative control")
            yield dict(
                **key,
                metric=metric,
                arm=arm,
                pool_diff=int(src[0][72] != src[1][72]),
                input_diff=int(blocks[0][149] != blocks[1][149]),
                distinct=int(resp[0] != resp[1]),
                contrast=int(a != b),
                reciprocal=int(resp[0] != resp[1] and [a, b] == resp[1::-1]),
                matches_R2=int([a, b] == resp[-2:]),
                same_R2_state=int(
                    all(blocks[2 * j + h][:148] == blocks[8 + h][:148] for h in (0, 1))
                ),
            )


def analyze(root, out):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    meta = json.loads((root / "keys.json").read_text())
    check(digest(raw) == meta["sha256"] and sum(meta["sizes"]) == len(raw), "archive")
    episodes, rows = [], []
    pos = 0
    for n, size in zip(SEEDS, meta["sizes"], strict=True):
        end = pos + size
        while pos < end:
            d, s, t, status = struct.unpack_from(">BHHB", raw, pos)
            pos += 6
            key = dict(
                seed=n, delay=d, start=s, t=t, status=status, complete=int(t <= 384)
            )
            episodes.append(key)
            if status in (2, 4) and t <= 384:
                width = 148 + 4 * (448 - t)
                rows.extend(
                    evaluate(
                        key,
                        [
                            raw[i : i + width]
                            for i in range(pos, pos + 10 * width, width)
                        ],
                    )
                )
                pos += 10 * width
        check(pos == end, "layout")
    out.mkdir(parents=True, exist_ok=True)
    save(out, "episodes.csv", episodes)
    if rows:
        save(out, "pairs.csv", rows)
    print(Counter((r["status"], r["complete"]) for r in episodes))


if __name__ == "__main__":
    if len(sys.argv) == 2:
        path = collect(Path(sys.argv[1]))
        analyze(path, path)
    else:
        analyze(Path(sys.argv[1]), Path(sys.argv[2]))
