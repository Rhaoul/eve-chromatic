"""Generate and freeze alerts on N, label separately and verify SM83 snapshots."""

import gzip
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

from predictors import CASES, build, check, digest, parity, recompute, twice, verify


def compile_memory(out):
    build(out)
    src = Path("experiments/predictors.c").read_text(encoding="utf8")
    check(src.count("int main(") == 1, "entry point")
    (out / "frozen_predictors.h").write_text(
        src.replace("int main(", "int original_main("), encoding="utf8"
    )
    ref = out / "reference.c"
    ref.write_text(
        ref.read_text().replace("735001", "736001").replace("735064", "736064"),
        encoding="utf8",
    )
    for path, exe in [
        (ref, "recovery.exe"),
        (Path("experiments/local_memory.c"), "predict.exe"),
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


def history(signal):
    return sum((x >= 64) * 2**i for i, x in enumerate(reversed(signal[-8:])))


def rules(obs, bits):
    old = recompute(obs)
    m, z, a = [bool(old & (1 << k)) for k in (1, 2, 6)]
    x, q, e, _, w, g, h, px, pq, pe = obs[:10]
    margin = (w * g + (64 - w) * h) // 128 - q // 4
    active = 0 < x < 16 and 3 <= e <= 12 and -6 <= margin <= 0
    sig = active and px >= 64
    charge = sig and pq >= q + 7
    flags = [
        m,
        z,
        a,
        m or active,
        m or sig,
        m or charge,
        m or (charge and pe == 0),
        m or (active and bits != 0),
        (m and not bits) or (active and bits % 2 == 1),
    ]
    return sum(int(flag) << i for i, flag in enumerate(flags))


def main(out):
    verify()
    out.mkdir(parents=True)
    compile_memory(out)
    alerts = twice(out, "predict")
    sha = digest(alerts)
    (out / "alerts.sha256").write_text(sha + "\n")
    labels = twice(out, "label")
    p = iter(alerts.splitlines())
    y = iter(labels.splitlines())
    jobs = {(736001, h, b, d) for h, b in CASES for d in (1, 13, 32)}
    first = None
    truth = {}
    data = bytearray(
        b"seed,case,d,s,mask,bits,x,q,e,r,w,g,h,px,pq,pe,pr,pw,pg,ph,N,J,U,V,target\n"
    )
    for number, (h, b), d in product(range(736001, 736065), CASES, range(1, 33)):
        prefix = bytes.fromhex(next(p).decode())
        check(len(prefix) == (0 if h == "C" else 256) + b + d, "prefix")
        for s in range(1, 33):
            line = next(p)
            mask, bits, *obs = map(int, line.split(b","))
            n, j, u, v, *local = map(int, next(y).split(b","))
            check(obs == local and prefix[-1] == obs[7], "local")
            check(bits == history(prefix) and mask == rules(obs, bits), "rules")
            prefix += bytes([obs[0]])
            key = number, h, b, d
            check(truth.setdefault(key, n) == n, "N")
            target = int(
                bool(n) != bool(j) and bool(n) != bool(u) and bool(j) != bool(v)
            )
            if first is None and (h, b) == ("S", 16) and target and not mask & 1:
                first = number
                jobs.update((number, h, b, k) for k in range(1, 33))
            data.extend(
                f"{number},{h}{b},{d},{s},".encode()
                + line
                + f",{n},{j},{u},{v},{target}\n".encode()
            )
    check(next(p, None) is None and next(y, None) is None, "excess")
    (out / "runs.csv.gz").write_bytes(gzip.compress(data, compresslevel=6, mtime=0))
    with ProcessPoolExecutor(4) as pool:
        tests = list(
            pool.map(parity, [(out, *job, truth[job]) for job in sorted(jobs)])
        )
    verify()
    meta = dict(csv_sha256=digest(data), alerts_sha256=sha, tests=tests)
    (out / "parity.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
