"""Generate alerts first. Then independently label them and verify on SM83."""

import gzip
import json
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
import subprocess
import sys

from neighbours import CASES, check, compile_bench, digest, parity, verify


def build(out):
    compile_bench(out)
    src = Path("experiments/substitutions.c").read_text(encoding="utf8")
    (out / "splices.h").write_text(src[: src.index("int main(")], encoding="utf8")
    ref = out / "reference.c"
    ref.write_text(
        ref.read_text().replace("733001", "735001").replace("733064", "735064"),
        encoding="utf8",
    )
    for path, exe in [
        (ref, "recovery.exe"),
        (Path("experiments/predictors.c"), "predict.exe"),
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


def twice(out, mode):
    command = [out / "predict.exe", mode]
    first = subprocess.check_output(command)
    check(first == subprocess.check_output(command), mode)
    return first.replace(b"\r\n", b"\n")


def recompute(local):
    x, q, e, r, w, g, h, px, pq, pe, _, pw, pg, ph = local
    m = (w * g + (64 - w) * h) // 128 - q // 4
    p = (pw * pg + (64 - pw) * ph) // 128 - max(0, pq - 8) // 4
    low = x == 0 and e in (3, 4)
    rules = [
        low,
        low and abs(m) <= 2,
        low and m == 0,
        low and -2 <= m <= 0,
        low and abs(m) <= 2 and r >= 4,
        x == 0 and 3 <= e <= 12 and abs(m) <= 2,
        px == 0 and pe in (5, 6) and abs(p) <= 2,
    ]
    return sum(int(flag) * 2**i for i, flag in enumerate(rules))


def main(out):
    verify()
    out.mkdir(parents=True)
    build(out)
    alerts = twice(out, "predict")
    sha = digest(alerts)
    (out / "alerts.sha256").write_text(sha + "\n")
    labels = twice(out, "label")
    jobs = {(735001, h, b, d) for h, b in CASES for d in (1, 13, 32)}
    first = None
    truth = {}
    grid = product(range(735001, 735065), CASES, range(1, 33), range(1, 33))
    data = bytearray(
        b"seed,case,d,s,mask,x,q,e,r,w,g,h,px,pq,pe,pr,pw,pg,ph,N,J,U,V,target\n"
    )
    for (number, (h, b), d, s), p, y in zip(
        grid, alerts.splitlines(), labels.splitlines(), strict=True
    ):
        mask, *obs = map(int, p.split(b","))
        n, j, u, v, *local = map(int, y.split(b","))
        check(obs == local and mask == recompute(obs), "observations/alerts")
        key = number, h, b, d
        check(truth.setdefault(key, n) == n, "N")
        target = int(bool(n) != bool(j) and bool(n) != bool(u) and bool(j) != bool(v))
        if first is None and h == "R" and target:
            first = number
            jobs.update((number, h, b, k) for k in range(1, 33))
        data.extend(
            f"{number},{h}{b},{d},{s},".encode()
            + p
            + f",{n},{j},{u},{v},{target}\n".encode()
        )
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
