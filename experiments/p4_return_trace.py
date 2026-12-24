"""Audit one omission per original cell-8 return, against the natural archive."""

import json
import lzma
import sys
from pathlib import Path
from distance import twice
from cell_stability_summary import save
from p4_natural_summary import trajectories, episodes, cuts
from time_space import STABLE_CODES, check, compile_test, digest, verify


def selected():
    for n, d, stop, data in trajectories(Path("docs/reports/data/p4_natural")):
        for r in episodes(n, d, stop, data):
            if (
                r["cell"] == 8
                and r["outcome"] == "return"
                and any(z["post"] and z["net"] for z in cuts(r))
            ):
                t = r["end"]
                yield (n, d, r["start"], t), data[150 * (t - 1) :]


def collect(root):
    verify()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    jobs = list(selected())
    check(len(jobs) == 884 and sum(not k[1] for k, _ in jobs) == 28, "selection")
    lines = twice(
        root, "p4_return_trace", [f"{k[-1]} {data[2:150].hex()}" for k, data in jobs]
    )
    records = bytearray()
    for ((n, d, start, t), data), line in zip(jobs, lines, strict=True):
        raw = bytes.fromhex(line)
        check(len(raw) == 1 + 296 * (513 - t), "length")
        records.append(raw[0])
        for j in range(513 - t):
            i = 1 + j * 296
            a, b = raw[i : i + 148], raw[i + 148 : i + 296]
            check(a == data[152 + j * 150 : 300 + j * 150], "intact")
            check(raw[0] or a == b, "null input")
            flags = (a[32:36] != b[32:36]) + 2 * (a[:64] != b[:64]) + 4 * (a != b)
            records.extend((a[32], b[32], b[34], flags))
    verify()
    out = root / "analysis"
    out.mkdir()
    (out / "pairs.xz").write_bytes(lzma.compress(records))
    (out / "keys.json").write_text(
        json.dumps(dict(keys=[k for k, _ in jobs], sha256=digest(records))) + "\n"
    )
    return out


def analyze(root, out):
    raw = lzma.decompress((root / "pairs.xz").read_bytes())
    meta = json.loads((root / "keys.json").read_text())
    check(digest(raw) == meta["sha256"] and len(meta["keys"]) == 884, "archive")
    pos = 0
    rows = []
    for n, d, start, t in meta["keys"]:
        u = raw[pos]
        pos += 1
        block = raw[pos : pos + 4 * (513 - t)]
        pos += len(block)
        a, b, e, flags = [block[i::4] for i in range(4)]
        check(a[0] > 0 and len(flags) == 513 - t, "return")
        delay = next((i for i, x in enumerate(b) if x), None)
        death = next((t + i for i, x in enumerate(b) if not x and not e[i]), None)
        reunion = next((t + i for i, x in enumerate(flags) if not x), None)
        check(reunion is None or not any(flags[reunion - t :]), "reunion")
        changes = [int((x >= 84) != (y >= 84)) for x, y in zip(a, b)]
        row = dict(
            seed=n,
            delay=d,
            start=start,
            t=t,
            input8=u,
            reference=a[0],
            omission=b[0],
            lag=delay,
            death=death,
            reunion=reunion,
            em_change=changes[0],
            em_changes=sum(changes),
            em_later=sum(changes[1:]),
            ref_em=sum(x >= 84 for x in a),
            omit_em=sum(x >= 84 for x in b),
        )
        for label, j in (("16", 16), ("64", 64), ("end", -1)):
            for name, mask in (("cell", 1), ("ring", 2), ("full", 4)):
                row[name + label] = (
                    int(bool(flags[j] & mask)) if j < len(flags) else None
                )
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
