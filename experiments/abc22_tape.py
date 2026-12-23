"""Replay the frozen ABC22 cohort and record the actual pre-update donors."""

import csv
import json
import lzma
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from abc22 import key
from cell_stability_summary import save
from distance import twice
from time_space import STABLE_CODES, check, compile_test, digest, parity, verify

ROOT = Path("docs/reports/data/abc22")
SHA = "415565b5393a0979433a258827108b67c3a410d7e3af37fb2fbc67a5e1d95b0f"


def cohort():
    path = ROOT / "union.csv"
    check(digest(path.read_bytes().replace(b"\r\n", b"\n")) == SHA, "pair list")
    with path.open() as f:
        pairs = [(r["positive"], r["negative"]) for r in csv.DictReader(f)]
    labels = {}
    for pair in pairs:
        for addr, y in zip(pair, (1, 0)):
            n, c, d, s = addr.split("/")
            check(
                c == "P4" and int(d) + int(s) == 22 and labels.setdefault(addr, y) == y,
                "cohort",
            )
    check((len(pairs), len(labels), sum(labels.values())) == (205, 360, 190), "counts")
    return pairs, labels


def archived(labels):
    meta = json.loads((ROOT / "parity.json").read_text())
    for lot, m in enumerate(meta):
        raw = lzma.decompress((ROOT / f"{lot + 1:02d}.bin.xz").read_bytes())
        check(digest(raw) == m["packed_sha256"], "archive")
        items = []
        for addr in labels:
            n, _, d, s = addr.split("/")
            block, index = divmod(int(n) - 760001, 64)
            if block == lot:
                items.append((int(n), int(d), int(s), addr))
        for rank, (n, d, s, addr) in enumerate(sorted(items)):
            base = 936 * (160 * ((n - 760001) % 64) + 96 + d - 1)
            k = key(raw, base + 13 * (s + 7))
            times = struct.unpack_from("<4H", raw, base + 525 + 13 * (s - 1))
            yield addr, n, d, k, times, rank < 2


def main(out):
    verify()
    pairs, labels = cohort()
    items = list(archived(labels))
    check(len(items) == 360, "trials")
    out.mkdir(parents=True)
    compile_test(out, STABLE_CODES, crossed=True, abc_first=760001)
    lines = twice(out, "abc22_tape", [f"{n} {d}" for _, n, d, *_ in items])
    rows = {}
    jobs = {}
    for (addr, n, d, k, times, test), line in zip(items, lines, strict=True):
        *values, hexkey = line.split()
        sn, sd, base, N, J, U, V, left, right = map(int, values)
        check(
            (sn, sd) == (n, d) and (N, J, U, V) == times and bytes.fromhex(hexkey) == k,
            "archive match",
        )
        check(
            int(tuple(map(bool, times)) in ((1, 0, 0, 1), (0, 1, 1, 0)))
            == labels[addr],
            "label",
        )
        rows[addr] = dict(
            trial=addr,
            target=labels[addr],
            x=k[0],
            w=k[4],
            nl=k[5],
            nr=k[6],
            tl=left,
            tr=right,
            base=base,
            N=N,
            J=J,
            U=U,
            V=V,
            key=hexkey,
        )
        if test:
            for delay, death, signals in [
                (d, N, k[5:7]),
                (0, base, bytes([left, right])),
            ]:
                job = (out, n, "P", 4, delay, death)
                check(jobs.setdefault(job, signals) == signals, "repeated donor")
    check(all(rows[p]["key"] == rows[q]["key"] for p, q in pairs), "pair identity")
    with ProcessPoolExecutor(6) as pool:
        tests = list(pool.map(parity, jobs))
    for job, z in zip(jobs, tests, strict=True):
        _, n, _, _, delay, _ = job
        data = (out / f"{n}-P-4-{delay}.bin").read_bytes()
        check(
            digest(data) == z["sha256"]
            and bytes(data[280 * 148 + i] for i in (60, 4)) == jobs[job],
            "SM83 signals",
        )
    verify()
    dest = out / "analysis"
    dest.mkdir()
    save(dest, "donors.csv", list(rows.values()))
    meta = dict(
        pair_sha256=SHA,
        native_sha256=digest(("\n".join(lines) + "\n").encode()),
        tests=tests,
    )
    (dest / "parity.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
