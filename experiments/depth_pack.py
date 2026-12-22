"""Pack complete local histories, measured issues and the 32 frozen decisions."""

import csv
import gzip
import json
import lzma
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
from struct import Struct

from cell_stability_summary import trace_check
from crossed import SHA, archive
from pass11 import Session, seed
from time_space import CASES, check, digest

SAMPLE = Struct("<7sBBI4H")
OFFSETS = (0, 1, 2, 64, 3, 60, 4)


def grid(lot):
    first = 756001 + 64 * (lot - 1)
    for n, (h, dose), d in product(range(first, first + 64), CASES, range(1, 33)):
        yield n, h + str(dose), d, (0 if h == "C" else 256) + dose + d


def pack(args):
    root, lot = args
    base = root / f"{lot:02d}"
    out = root / "analysis"
    meta = json.loads((base / "parity.json").read_text())
    prefix = gzip.decompress((base / "prefix.bin.gz").read_bytes())
    raw = gzip.decompress((base / "runs.csv.gz").read_bytes())
    check(
        meta["tables_sha256"] == SHA
        and meta["csv_sha256"] == digest(raw)
        and meta["prefix_sha256"] == digest(prefix),
        "inputs",
    )
    traces = {}
    number = 756001 + (lot - 1) * 64
    session = Session(seed(number))
    try:
        while session.initial is None:
            session.advance()
        initial = session.initial
    finally:
        session.gb.stop(save=False)
    for z in meta["tests"]:
        n, h, b, d = (z[k] for k in ("seed", "history", "dose", "delay"))
        trace = (base / f"{n}-{h}-{b}-{d}.bin").read_bytes()
        check(n == number and digest(trace) == z["sha256"], "SM83")
        traces[n, h + str(b), d] = trace
    check(len(traces) == (44 if lot == 1 else 1), "parity coverage")
    rows = csv.reader(raw.decode().splitlines())
    check(
        next(rows)[22:] == ["B", "T1", "TL", "H", "N", "J", "U", "V", "target"],
        "columns",
    )
    buf = bytearray()
    offset = checked = 0
    for n, case, d, length in grid(lot):
        hist = prefix[offset : offset + 7 * length]
        offset += len(hist)
        buf.extend(hist)
        trace = traces.get((n, case, d))
        if trace:
            states = initial + trace
            check(
                hist
                == bytes(states[148 * i + j] for i in range(length) for j in OFFSETS),
                "prefix parity",
            )
            checked += length
        prev = hist[-7:]
        for s in range(1, 33):
            r = next(rows)
            check(r[:4] == [str(n), case, str(d), str(s)], "order")
            now = bytes(map(int, r[6:13]))
            check(bytes(map(int, r[13:20])) == prev, "previous")
            prev = now
            if trace:
                trace_check(trace, d, s, now, list(map(int, r[22:26])))
                checked += 1
            v = (int(r[20]) + int(r[21])) // 2
            buf.extend(SAMPLE.pack(now, v, int(r[4]), int(r[5]), *map(int, r[26:30])))
    check(offset == len(prefix) and next(rows, None) is None, "length")
    dest = out / f"{lot:02d}.bin.xz"
    dest.write_bytes(lzma.compress(buf, preset=2))
    check(lzma.decompress(dest.read_bytes()) == buf, "round trip")
    meta.update(packed_sha256=digest(buf), local_checked=checked, initial=initial.hex())
    print("packed", lot, checked, flush=True)
    return meta


if __name__ == "__main__":
    root = Path(sys.argv[1])
    archive()
    out = root / "analysis"
    out.mkdir(exist_ok=True)
    with ProcessPoolExecutor(5) as pool:
        checks = list(pool.map(pack, [(root, i) for i in range(1, 17)]))
    (out / "parity.json").write_text(json.dumps(checks, indent=2) + "\n")
