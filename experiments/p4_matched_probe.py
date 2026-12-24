"""Contrast pulse responses after matching the four local bytes."""

import json
import lzma
import sys
import struct
from pathlib import Path
from distance import twice
from cell_stability_summary import save
from p4_return_trace import selected
from time_space import STABLE_CODES, check, compile_test, digest, verify


def collect(root):
    verify()
    source = Path("docs/reports/data/p4_return_trace")
    raw = lzma.decompress((source / "pairs.xz").read_bytes())
    meta = json.loads((source / "keys.json").read_text())
    check(digest(raw) == meta["sha256"], "source")
    cases = []
    pos = 0
    for (key, data), stored in zip(selected(), meta["keys"], strict=True):
        check(list(key) == stored, "key")
        n, d, s, t = key
        end = pos + 1 + 4 * (513 - t)
        control = raw[pos + 1 : end]
        pos = end
        if d and t + 64 <= 512 and control[259] in (0, 6):
            cases.append((key, data[2:150], control))
    check(
        pos == len(raw) and sum(r[259] == 6 for _, _, r in cases) == 160, "population"
    )
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    lines = twice(
        root, "p4_matched_probe", [f"{k[-1]} {pre.hex()}" for k, pre, _ in cases]
    )
    records = bytearray()
    for line, (k, _, control) in zip(lines, cases, strict=True):
        b = bytes.fromhex(line)
        check(
            b[:260] + b"".join(b[i : i + 4] for i in range(262, len(b), 8)) == control,
            "free arms",
        )
        records.extend(b)
    verify()
    out = root / "analysis"
    out.mkdir()
    (out / "runs.xz").write_bytes(lzma.compress(records))
    (out / "keys.json").write_text(
        json.dumps(dict(keys=[k for k, _, _ in cases], sha256=digest(records))) + "\n"
    )
    return out


def analyze(root, out):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    meta = json.loads((root / "keys.json").read_text())
    check(digest(raw) == meta["sha256"], "archive")
    pos = 0
    rows = []
    for n, d, start, t in meta["keys"]:
        size = 262 + 8 * (512 - t - 64)
        b = raw[pos : pos + size]
        pos += size
        control = int(b[259] == 0)
        data = list(struct.iter_unpack("8B", b[262:]))
        row = dict(
            seed=n,
            delay=d,
            start=start,
            t=t,
            control=control,
            follow=len(data),
            pool_I=b[260],
            pool_O=b[261],
            input_I=data[0][4] if data else None,
            input_O=data[0][5] if data else None,
        )
        for label in ("signal", "bit"):
            values = []
            for a, o, _, _, _, _, ap, op in data:
                if label == "bit":
                    a, o, ap, op = (int(x >= 84) for x in (a, o, ap, op))
                values.append((op - o) - (ap - a))
            check(not control or not any(values), "negative control")
            row[label + "_now"] = values[0] if values else None
            row[label + "_first"] = next(
                (j + 1 for j, v in enumerate(values) if v), None
            )
            row[label + "_count64"] = sum(bool(v) for v in values[:64])
            row[label + "_sum64"] = sum(values[:64])
        rows.append(row)
    check(pos == len(raw), "end")
    out.mkdir(parents=True, exist_ok=True)
    save(out, "outcomes.csv", rows)


if __name__ == "__main__":
    if len(sys.argv) == 2:
        path = collect(Path(sys.argv[1]))
        analyze(path, path)
    else:
        analyze(Path(sys.argv[1]), Path(sys.argv[2]))
