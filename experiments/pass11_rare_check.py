"""Audit PASS 11 raw traces without PyBoy, including an integer Brier recomputation."""

import csv
import hashlib
from pathlib import Path
import struct
import sys


def audit(data, arm, dense, schedule=None):
    assert len(data) == 1200 * 148
    p = [128] * 34
    err = [16384] * 9
    history = prev = 0
    lag = 255
    natural = data[32::148]
    effective = bytes(x & 1 for x in data[132::148])
    assert data[133::148] == bytes(3) + effective[:-3]
    assert effective[:176] == bytes(x >= 84 for x in natural[:176])
    if schedule is not None:
        assert effective[176:] == schedule
    elif arm in ("N", "T"):
        index = 0
        for x, e in zip(natural[176:], effective[176:]):
            assert e == (x >= 84 and (arm == "N" or index % 16 == 0))
            index += x >= 84
    else:
        for i in range(176, 1200, 64):
            assert sum(effective[i : i + 64]) == {"D": 32, "R": 1, "Z": 0, "U": 64}[arm]
        if arm == "R":
            assert all(a <= b for a, b in zip(effective, dense))
    exits = []
    for i, em in enumerate(effective):
        row = data[148 * i : 148 * (i + 1)]
        assert int.from_bytes(row[140:144], "little") == i + 1
        history = (2 * history + em) % 256
        assert history == row[132]
        y = 255 * row[133]
        keys = [prev] + [2 + 4 * d + 2 * prev + ((history >> d) & 1) for d in range(8)]
        for j, k in enumerate(keys):
            err[j] = (127 * err[j] + (p[k] - y) ** 2 + 64) // 128
            p[k] = (7 * p[k] + y + 4) // 8
        assert bytes(p) == row[80:114] and tuple(err) == struct.unpack_from("<9H", row, 114)
        if lag != 255:
            gain = err[0] - err[1 + lag]
            assert (row[136] == 255) == (gain <= 768)
            if row[136] == 255 and i >= 176:
                exits.append((i + 1, gain))
        lag, prev = row[136], row[133]
    return effective, exits


def main(root):
    if not __debug__:
        raise RuntimeError("Run without -O")
    with (root / "rare.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 144
    for i, r in enumerate(rows):
        seed, arm = 41001 + i // 6, "NDRZUT"[i % 6]
        assert int(r["seed"]) == seed and r["arm"] == arm
        folder = root / str(seed) / arm
        data = (folder / "trace.bin").read_bytes()
        assert data == (folder / "fixed.bin").read_bytes()
        assert hashlib.sha256(data).hexdigest() == r["trace_sha256"]
        if arm == "N":
            prefix = data[: 176 * 148]
            dense = None
        assert data[: 176 * 148] == prefix
        em, exits = audit(data, arm, dense)
        if arm == "D":
            dense = em
        assert sum(em[176:]) == int(r["emissions"])
        assert len(exits) == int(r["drops"])
        if exits:
            assert exits[0] == (int(r["first"]), int(r["gain_exit"]))
    print("Verified 144 traces, 172800 ticks and 1555200 Brier averages")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
