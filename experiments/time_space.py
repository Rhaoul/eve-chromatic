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
SPLIT_CODES = ("B", "T1", "TS", "MS", "V1", "VS")
LOW_CODES = SPLIT_CODES + ("TL", "VL")
HYBRID_CODES = ("B", "T1", "T4", "MS", "V1", "H", "TL", "VL")
SIZE_CODES = ("B", "T1", "TL64", "H64", "TL256", "H256", "TL1024", "H1024")
STABLE_CODES = ("B", "T1", "TL", "H")
FIRST_TEST = {
    CODES: 738001,
    SPLIT_CODES: 740001,
    LOW_CODES: 742001,
    HYBRID_CODES: 744001,
    SIZE_CODES: 747001,
    STABLE_CODES: 753001,
}


def compile_test(out, codes, crossed=False, depth=False, abc_first=None):
    check(not abc_first or (crossed and not depth), "ABC needs frozen tables")
    check(not depth or crossed, "depth needs frozen tables")
    check(not crossed or codes == STABLE_CODES, "crossed representation")
    compile_memory(out)
    src = Path("experiments/local_memory.c").read_text(encoding="utf8")
    (out / "controls.h").write_text(
        src[: src.index("static void stream")], encoding="utf8"
    )
    ref = out / "reference.c"
    first = (756001 if depth else 754001) if crossed else FIRST_TEST[codes]
    if abc_first:
        first = abc_first
    ref.write_text(
        ref.read_text()
        .replace("736001", str(first))
        .replace("736064", str(first + (1023 if crossed else 63))),
        encoding="utf8",
    )
    for path, exe in [
        (ref, "recovery.exe"),
        (Path("experiments/time_space.c"), "test.exe"),
    ]:
        subprocess.run(
            [
                "gcc",
                *(["-DCROSSED"] if crossed else []),
                *(["-DDEPTH"] if depth else []),
                *([f"-DABC_GRID={first}u"] if abc_first else []),
                *{
                    CODES: [],
                    SPLIT_CODES: ["-DSPLIT_INDEX"],
                    LOW_CODES: ["-DLOW_BITS"],
                    HYBRID_CODES: ["-DHYBRID"],
                    SIZE_CODES: ["-DSIZE_SERIES"],
                    STABLE_CODES: ["-DSTABILITY"],
                }[codes],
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


def features(now, history, left, right, codes=CODES):
    w, g, h = now[4:7]
    c = (w * g + (64 - w) * h) // 64
    if codes != CODES:
        high = ((c // 2 - now[1] // 4) % 8) * 32
        t, v = history[-1], (left + right) // 2
        if codes in (SIZE_CODES, STABLE_CODES):
            return [c, t] + [high + t % 32, high + t % 16 + 16 * ((v // 4) % 2)] * (
                1 if codes == STABLE_CODES else 3
            )
        result = [c, t, high + t // 8, high, v, high + v // 8]
        if codes == HYBRID_CODES:
            result[2] = high + t % 16
            result[5] = result[2] + 16 * ((v // 4) % 2)
        if codes in (LOW_CODES, HYBRID_CODES):
            result.extend([high + t % 32, high + v % 32])
        return result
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


def twice(out, mode, table, args=()):
    cmd = [out / "test.exe", mode, table, *args]
    data = subprocess.check_output(cmd)
    window = args[1] if len(args) == 2 and mode == "predict" else None
    before = window.read_bytes() if window else None
    check(data == subprocess.check_output(cmd), "repeat")
    if window:
        check(before == window.read_bytes(), "window repeat")
    return data.replace(b"\r\n", b"\n")


def stage(out, training, codes, block=0, crossed=False, depth=False, abc_first=None):
    check(not abc_first or (crossed and not depth), "ABC test only")
    check(not depth or crossed, "depth only on held-out data")
    start = FIRST_TEST[codes] - (1000 if training else 0)
    if crossed:
        check(not training and codes == STABLE_CODES and 0 <= block < 16, "test only")
        start = (756001 if depth else 754001) + 64 * block
    args = ()
    batched = codes in (SIZE_CODES, STABLE_CODES)
    if batched:
        args = (str(block),)
        if abc_first:
            start = abc_first + 64 * block
            args += (out / "windows.bin",)
        if training:
            start = (748001 if codes == STABLE_CODES else 745001) + 64 * block
    name = "calibration" if training else "test"
    table = "calibration" if training else out / "frozen.bin"
    packed = bytes(64 * len(codes)) if training else table.read_bytes()
    alerts = twice(out, "predict", table, args)
    sha = digest(alerts)
    if not (training and batched):
        (out / (name + ".sha256")).write_text(sha + "\n")
    labels = twice(out, "label", table, args)
    p = iter(alerts.splitlines())
    y = iter(labels.splitlines())
    counts = [[[0, 0] for _ in range(512)] for _ in codes]
    truth = {}
    data = bytearray(
        (
            "seed,case,d,s,controls,choices,x,q,e,r,w,g,h,px,pq,pe,pr,pw,pg,ph,l2,r2,"
            + ",".join(codes)
            + ",N,J,U,V,target\n"
        ).encode()
    )
    prefixes = bytearray()
    for n, (h, b), d in product(range(start, start + 64), CASES, range(1, 33)):
        hist = bytearray.fromhex(next(p).decode())
        if depth:
            prefixes.extend(hist)
            check(len(hist) % 7 == 0, "prefix width")
            previous = list(hist[-7:])
            hist = bytearray(
                (w * g + (64 - w) * z) // 64
                for w, g, z in zip(hist[4::7], hist[5::7], hist[6::7])
            )
        check(len(hist) == (0 if h == "C" else 256) + b + d, "prefix")
        for s in range(1, 33):
            line = next(p)
            ctrl, choice, *obs = map(int, line.split(b","))
            N, J, U, V, *local = map(int, next(y).split(b","))
            check(local == obs[:14] and ctrl == rules(local, 0) & 79, "controls")
            if depth:
                check(previous == local[7:14], "local history")
                previous = local[:7]
            fs = features(local, hist, *obs[14:16], codes=codes)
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
                    if codes != STABLE_CODES:
                        expected |= (
                            (packed[64 * k + index // 8] >> (index % 8)) & 1
                        ) << k
                if codes == STABLE_CODES and not training:
                    for k, v in enumerate(fs[2:] * 16):
                        index = v + (0 if ctrl & 1 else 256)
                        expected |= (
                            (packed[64 * k + index // 8] >> (index % 8)) & 1
                        ) << k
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
        if batched:
            if codes == SIZE_CODES:
                check(counts[2:4] == counts[4:6] == counts[6:8], "paired counts")
            return dict(
                first=start,
                alerts_sha256=sha,
                labels_sha256=digest(labels),
                counts=counts[:4],
            )
        bits = bytearray(64 * len(codes))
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
                code: bits[k * 64 : k * 64 + 64].hex() for k, code in enumerate(codes)
            },
            counts=dict(zip(codes, counts)),
        )
        (out / "calibration.json").write_text(json.dumps(meta) + "\n")
        print("frozen", digest(bits), flush=True)
        return
    check(packed == table.read_bytes(), "table changed")
    if depth:
        (out / "prefix.bin.gz").write_bytes(
            gzip.compress(prefixes, compresslevel=3, mtime=0)
        )
    (out / "runs.csv.gz").write_bytes(gzip.compress(data, compresslevel=6, mtime=0))
    jobs = {(start, h, b, d) for h, b in CASES for d in (1, 13, 32)}
    jobs.update((start, "C", 14, d) for d in range(1, 33))
    if crossed and block:
        job = (start, "S", 16, 13)
        tests = [parity((out, *job, truth[job]))]
    else:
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
    if depth:
        meta["prefix_sha256"] = digest(prefixes)
    if abc_first:
        meta["windows_sha256"] = digest((out / "windows.bin").read_bytes())
    (out / "parity.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    root = Path(sys.argv[1])
    verify()
    root.mkdir(parents=True)
    modes = {
        (): CODES,
        ("--split",): SPLIT_CODES,
        ("--low",): LOW_CODES,
        ("--hybrid",): HYBRID_CODES,
    }
    check(tuple(sys.argv[2:]) in modes, "expected [--split | --low | --hybrid]")
    selected = modes[tuple(sys.argv[2:])]
    compile_test(root, selected)
    stage(root, True, selected)
    stage(root, False, selected)
