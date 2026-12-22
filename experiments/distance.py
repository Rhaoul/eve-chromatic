"""Replay exactly the 44 archived trials. Export only the pre-decision ring."""

import csv
import json
import lzma
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from pass11 import Session, seed
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

ARCHIVE = Path("docs/reports/data/depth")
PAIR_SHA = "3e60c96c8fc25eb03e3225d2570091c701a8a5fd93aca7d5cefdf41e64dc33d2"
STEPS = 282


def cohort():
    path = ARCHIVE / "identical_K9.csv"
    check(digest(path.read_bytes().replace(b"\r\n", b"\n")) == PAIR_SHA, "pair list")
    with path.open() as f:
        pairs = list(csv.DictReader(f))
    trials = {}
    for pair in pairs:
        for side, field in (("positive", "pos_NJUV"), ("negative", "neg_NJUV")):
            key = pair[side]
            n, prep, d, s = key.split()
            check(
                prep == "P4"
                and int(d) + int(s) == 22
                and int(pair["length"]) == STEPS - 1,
                "cutoff",
            )
            trials[key] = pair[field]
    check(len(pairs) == 22 and len(trials) == 44, "cohort")
    return pairs, trials


def twice(out, probe, items):
    exe = out / (probe + ".exe")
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
            f"experiments/{probe}.c",
            "-o",
            exe,
        ],
        check=True,
    )
    data = "".join(k + "\n" for k in items)

    def run():
        return subprocess.check_output([exe], text=True, input=data).splitlines()

    result = run()
    check(result == run() and len(result) == len(items), "probe repeat")
    return result


def acquire(args):
    out, key, initial, expected = args
    n, _, d, _ = key.split()
    path = out / f"{n}-P-4-{d}.bin"
    subprocess.run(
        [out / "recovery.exe", "P", "4", d, path, n], check=True, stdout=subprocess.PIPE
    )
    first = path.read_bytes()
    result = parity((out, int(n), "P", 4, int(d), int(expected.split()[0])))
    check(first == path.read_bytes(), "native repeat")
    session = Session(seed(int(n)))
    try:
        while session.initial is None:
            session.advance()
        check(session.initial == initial, "cold state")
    finally:
        session.gb.stop(save=False)
    # Index 0 is cold. Last allowed state is after 256+4+21 updates.
    trace = initial + first[: (STEPS - 1) * 148]
    ring = b"".join(trace[i : i + 80] for i in range(0, len(trace), 148))
    check(len(ring) == 80 * STEPS, "ring length")
    result.update(trial=key, ring_sha256=digest(ring), initial_sha256=digest(initial))
    return result, ring


def main(out):
    verify()
    _, trials = cohort()
    out.mkdir(parents=True)
    compile_test(out, STABLE_CODES, crossed=True, depth=True)
    cold = twice(out, "distance_initial", [k.split()[0] for k in trials])
    audit = twice(out, "depth_replay", trials)
    for result, expected in zip(audit, trials.values(), strict=True):
        check(" ".join(result.split()[:4]) == expected, "NJUV")
    jobs = [
        (out, key, bytes.fromhex(c), trials[key])
        for key, c in zip(trials, cold, strict=True)
    ]
    with ProcessPoolExecutor(6) as pool:
        results = list(pool.map(acquire, jobs))
    verify()
    root = out / "analysis"
    root.mkdir()
    raw = b"".join(buf for _, buf in results)
    (root / "rings.bin.xz").write_bytes(lzma.compress(raw))
    meta = dict(
        pair_sha256=PAIR_SHA, rings_sha256=digest(raw), checks=[r for r, _ in results]
    )
    (root / "parity.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
