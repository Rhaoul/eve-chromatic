"""Audit 312 branches and compare both backgrounds at equal energy."""

import json
import lzma
import sys
from pathlib import Path
from collections import Counter
from cell_stability_summary import save
from p4_203 import transition
from p4_d11_energy import ARMS, SOURCE, WIDTH, backgrounds, natural, check, digest


def audit(n, base, e, buf, pre, ticks):
    prev = bytearray(pre)
    prev[2] = e
    death = revival = first = 0
    key = dict(seed=n, base=base, energy14=e)
    for t in range(15, 513):
        pos = (t - 15) * 180
        row = buf[pos : pos + 180]
        item = transition(prev, row, 0, 0)
        for i in range(1, 16):
            transition(prev, row, i, 0)
        if not first and row[164]:
            first = t
        if not death and row[0] == row[2] == 0:
            death = t
        if death and not revival and (row[0] or row[2]):
            revival = t
        if t in (15, 22, 23, 24, 512):
            ticks.append(dict(**key, tick=t, **item))
        prev = row
    return dict(
        **key,
        death=death,
        revival=revival,
        first_uptake=first,
        signal512=prev[0],
        charge512=prev[1],
        energy512=prev[2],
        weight512=prev[3],
        pool512=prev[64],
    )


def compare(n, e, a, b):
    record = dict(seed=n, energy14=e)
    for name, length in (("central", 4), ("state", 148), ("trace", 180)):
        diff = [
            j // 180 + 15
            for j in range(0, WIDTH, 180)
            if a[j : j + length] != b[j : j + length]
        ]
        record["first_" + name] = diff[0] if diff else 0
        record["last_" + name] = diff[-1] if diff else 0
        record["different_ticks_" + name] = len(diff)
        record["equal512_" + name] = int(512 not in diff)
    return record


def analyze(root, out):
    old = natural()
    states = backgrounds(old)
    meta = json.loads((root / "parity.json").read_text())
    raw = lzma.decompress((root / "runs.bin.xz").read_bytes())
    check(
        meta["source"] == SOURCE
        and meta["seeds"] == list(old)
        and list(map(tuple, meta["arms"])) == ARMS
        and digest(raw) == meta["sha256"]
        and len(raw) == len(old) * 4 * WIDTH,
        "layout",
    )
    outcomes, ticks, pairs, profiles = [], [], [], []
    for n in old:
        traces = {}
        result = {}
        for base, e in ARMS:
            pre, control = states[n, base]
            off = len(outcomes) * WIDTH
            buf = traces[base, e] = raw[off : off + WIDTH]
            check(pre[2] == (18 if base == 33 else 22), "original energy")
            if pre[2] == e:
                check(control == buf, "historical trajectory")
            row = result[base, e] = audit(n, base, e, buf, pre, ticks)
            outcomes.append(row)
        for e in (18, 22):
            pairs.append(compare(n, e, traces[33, e], traces[34, e]))
        a, b = [states[n, k][0] for k in (33, 34)]
        offsets = " ".join(str(i) for i in range(148) if i != 2 and a[i] != b[i])
        deaths = {f"death{base}_{e}": result[base, e]["death"] for base, e in ARMS}
        strict = all(
            result[base, e]["death"] == (23 if e == 18 else 0)
            and not result[base, e]["revival"]
            for base, e in ARMS
        )
        profiles.append(
            dict(seed=n, other_offsets=offsets, **deaths, strict=int(strict))
        )
    print(Counter(tuple(r.values())[2:] for r in profiles))
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in [
        ("outcomes", outcomes),
        ("ticks", ticks),
        ("pairs", pairs),
        ("profiles", profiles),
    ]:
        save(out, name + ".csv", rows)


if __name__ == "__main__":
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
