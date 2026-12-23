"""Audit the union by direct byte offsets, independent of ABC key grouping."""

import csv
import hashlib
import json
import lzma
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path


def check(ok, message):
    if not ok:
        raise ValueError(message)


def samples(root, first):
    metadata = json.loads((root / "parity.json").read_text())
    check(len(metadata) == 16, "lot count")
    for lot, meta in enumerate(metadata):
        seed = first + 64 * lot
        check(meta["tests"][0]["seed"] == seed, "campaign")
        data = lzma.decompress((root / f"{lot + 1:02d}.bin.xz").read_bytes())
        check(
            len(data) == 10240 * 936
            and hashlib.sha256(data).hexdigest() == meta["packed_sha256"],
            "archive",
        )
        for trial in range(10240):
            case = ("R12", "S15", "S16", "P4", "C14")[(trial // 32) % 5]
            base = 936 * trial
            for j in range(32):
                times = struct.unpack_from("<4H", data, base + 525 + j * 13)
                # The two binary outcomes must be opposite and exchanged.
                y = tuple(bool(t) for t in times) in (
                    (True, False, False, True),
                    (False, True, True, False),
                )
                yield (
                    data,
                    base + (8 + j) * 13,
                    y,
                    seed + trial // 160,
                    case,
                    trial % 32 + 1,
                    j + 1,
                )


def key(data, i):
    # Present 13 bytes, preceding R3 and eight earlier R2 samples per side.
    return (
        data[i : i + 13]
        + data[i - 4 : i - 2]
        + data[i - 97 : i : 13]
        + data[i - 96 : i : 13]
    )


def audit(root, first):
    positives = defaultdict(list)
    for data, i, y, n, c, d, s in samples(root, first):
        if y:
            positives[key(data, i)].append((n, c, d, s))
    pairs = []
    mixed = set()
    for data, i, y, n, c, d, s in samples(root, first):
        if not y:
            k = key(data, i)
            if k in positives:
                mixed.add(k)
                pairs.extend((p, (n, c, d, s)) for p in positives[k])
    with (root / "union.csv").open() as fp:
        expected = Counter((r["positive"], r["negative"]) for r in csv.DictReader(fp))
    actual = Counter(tuple("/".join(map(str, x)) for x in pair) for pair in pairs)
    check(actual == expected, "union pairs differ")
    with (root / "ambiguity.csv").open() as fp:
        m = next(r for r in csv.DictReader(fp) if r["mode"] == "union")
    check(len(mixed) == int(m["mixed"]), "mixed keys")
    return pairs


def location(x):
    return x[1], x[2] + x[3]


def report(pairs):
    counts = Counter((*location(p), *location(n)) for p, n in pairs)
    inside = counts["P4", 22, "P4", 22]
    return dict(
        pairs=len(pairs),
        inside=inside,
        outside=len(pairs) - inside,
        positives=len({p for p, n in pairs}),
        negatives=len({n for p, n in pairs}),
        same_delay=sum(p[2] == n[2] for p, n in pairs),
        verdict="empty"
        if not pairs
        else "exclusive"
        if inside == len(pairs)
        else "exception",
        locations=[[*k, v] for k, v in sorted(counts.items())],
    )


if __name__ == "__main__":
    root = Path(sys.argv[1])
    first = int(sys.argv[2])
    check(first in (758001, 760001), "unknown campaign")
    pairs = audit(root, first)
    result = dict(
        first=first,
        all_pairs=report(pairs),
        other_seed=report([(p, n) for p, n in pairs if p[0] != n[0]]),
    )
    print(json.dumps(result, indent=2))
