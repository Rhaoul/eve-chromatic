"""Run calibration before the evaluation and keep the held-out labels separate."""

import gzip
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

from local_memory import CASES, check, compile_memory, digest, parity, rules, verify

CODES = ("B", "T1", "T2", "T3", "V1", "V2")


def compile_test(out):
    compile_memory(out)
    src = Path("experiments/local_memory.c").read_text(encoding="utf8")
    (out / "controls.h").write_text(
        src[: src.index("static void stream")], encoding="utf8"
    )
    ref = out / "reference.c"
    ref.write_text(
        ref.read_text().replace("736001", "738001").replace("736064", "738064"),
        encoding="utf8",
    )
    for path, exe in [
        (ref, "recovery.exe"),
        (Path("experiments/time_space.c"), "test.exe"),
    ]:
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
                path,
                "-o",
                out / exe,
            ],
            check=True,
        )


def features(now, history, left, right):
    w, g, h = now[4:7]
    c = (w * g + (64 - w) * h) // 64
    last = [v >= 64 for v in history[-8:]] + [c >= 64]
    changes = sum((last[i] != last[i + 1]) << (7 - i) for i in range(8))
    return [
        c,
        history[-1],
        (c - history[-1]) % 256,
        changes,
        (left + right) // 2,
        abs(left - right),
    ]


def twice(out, mode, table):
    cmd = [out / "test.exe", mode, table]
    data = subprocess.check_output(cmd)
    check(data == subprocess.check_output(cmd), "repeat")
    return data.replace(b"\r\n", b"\n")


def stage(out, training):
    start = 737001 if training else 738001
    name = "calibration" if training else "test"
    table = "calibration" if training else out / "frozen.bin"
    packed = bytes(384) if training else table.read_bytes()
    alerts = twice(out, "predict", table)
    sha = digest(alerts)
    (out / (name + ".sha256")).write_text(sha + "\n")
    labels = twice(out, "label", table)
    p = iter(alerts.splitlines())
    y = iter(labels.splitlines())
    counts = [[[0, 0] for _ in range(512)] for _ in CODES]
    truth = {}
    data = bytearray(
        b"seed,case,d,s,controls,choices,x,q,e,r,w,g,h,px,pq,pe,pr,pw,pg,ph,l2,r2,B,T1,T2,T3,V1,V2,N,J,U,V,target\n"
    )
    for n, (h, b), d in product(range(start, start + 64), CASES, range(1, 33)):
        hist = bytearray.fromhex(next(p).decode())
        check(len(hist) == (0 if h == "C" else 256) + b + d, "prefix")
        for s in range(1, 33):
            line = next(p)
            ctrl, choice, *obs = map(int, line.split(b","))
            N, J, U, V, *local = map(int, next(y).split(b","))
            check(local == obs[:14] and ctrl == rules(local, 0) & 79, "controls")
            fs = features(local, hist, *obs[14:16])
            check(
                fs == obs[16:]
                and fs[1]
                == (local[11] * local[12] + (64 - local[11]) * local[13]) // 64,
                "features",
            )
            hist.append(fs[0])
            target = int(
                bool(N) != bool(J) and bool(N) != bool(U) and bool(J) != bool(V)
            )
            expected = 0
            if ctrl & 8:
                for k, v in enumerate(fs):
                    index = v + (0 if ctrl & 1 else 256)
                    counts[k][index][target] += 1
                    expected |= ((packed[64 * k + index // 8] >> (index % 8)) & 1) << k
            check(choice == expected, "decision")
            key = n, h, b, d
            check(truth.setdefault(key, N) == N, "outcome")
            if not training:
                data.extend(
                    f"{n},{h}{b},{d},{s},".encode()
                    + line
                    + f",{N},{J},{U},{V},{target}\n".encode()
                )
    check(next(p, None) is None and next(y, None) is None, "excess")
    if training:
        bits = bytearray(384)
        for k, rows in enumerate(counts):
            for i, (neg, pos) in enumerate(rows):
                if pos and 4 * pos >= pos + neg:
                    bits[64 * k + i // 8] |= 1 << (i % 8)
        (out / "frozen.bin").write_bytes(bits)
        meta = dict(
            alerts_sha256=sha,
            labels_sha256=digest(labels),
            tables_sha256=digest(bits),
            tables={
                code: bits[k * 64 : k * 64 + 64].hex() for k, code in enumerate(CODES)
            },
            counts=dict(zip(CODES, counts)),
        )
        (out / "calibration.json").write_text(json.dumps(meta) + "\n")
        print("frozen", digest(bits), flush=True)
        return
    check(packed == table.read_bytes(), "table changed")
    (out / "runs.csv.gz").write_bytes(gzip.compress(data, compresslevel=6, mtime=0))
    jobs = {(738001, h, b, d) for h, b in CASES for d in (1, 13, 32)}
    jobs.update((738001, "C", 14, d) for d in range(1, 33))
    with ProcessPoolExecutor(4) as pool:
        tests = list(
            pool.map(parity, [(out, *job, truth[job]) for job in sorted(jobs)])
        )
    verify()
    meta = dict(
        csv_sha256=digest(data),
        alerts_sha256=sha,
        tables_sha256=digest(packed),
        tests=tests,
    )
    (out / "parity.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    root = Path(sys.argv[1])
    verify()
    root.mkdir(parents=True)
    compile_test(root)
    stage(root, True)
    stage(root, False)
