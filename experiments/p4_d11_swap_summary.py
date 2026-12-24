"""Audit all transitions and compare the two substitutions to intact N."""

import json
import lzma
import sys
from pathlib import Path
from collections import Counter
from cell_stability_summary import save
from p4_203 import transition
from p4_d11_swap import SOURCE, WIDTH, ARMS, archive, check, digest


def audit(n, v, pre, buf, control, ticks):
    death = revival = first = 0
    prev = pre
    for t in range(13, 513):
        pos = (t - 13) * 180
        row = buf[pos : pos + 180]
        if not first and row != control[pos : pos + 180]:
            first = t
        item = transition(prev, row, 0, v if t == 13 else 0)
        for i in range(1, 16):
            transition(prev, row, i, 0)
        if not death and row[0] == row[2] == 0:
            death = t
        if death and not revival and (row[0] or row[2]):
            revival = t
        if t in (13, 14, 22, 23, 24, 512):
            ticks.append(dict(seed=n, arm=v or "N", tick=t, **item))
        prev = row
    return dict(
        seed=n,
        natural=pre[4],
        arm=v or "N",
        first_diff_N=first,
        death=death,
        revival=revival,
        signal13=buf[0],
        uptake14=buf[344],
        energy14=buf[182],
        signal512=prev[0],
        charge512=prev[1],
        energy512=prev[2],
        weight512=prev[3],
        pool512=prev[64],
    )


def analyze(root, out):
    old = archive()
    meta = json.loads((root / "parity.json").read_text())
    raw = lzma.decompress((root / "runs.bin.xz").read_bytes())
    check(
        meta["source"] == SOURCE
        and meta["seeds"] == list(old)
        and meta["arms"] == list(ARMS)
        and digest(raw) == meta["sha256"]
        and len(raw) == len(old) * 3 * WIDTH,
        "layout",
    )
    outcomes, ticks, pairs = [], [], []
    profiles = Counter()
    for n, b in old.items():
        pre = b[272 * 180 : 272 * 180 + 148]
        control = b[-WIDTH:]
        check(pre[4] == pre[60] and pre[4] in (32, 33, 34), "neighbors")
        results = {}
        traces = {}
        for v in ARMS:
            off = len(outcomes) * WIDTH
            buf = traces[v] = raw[off : off + WIDTH]
            if not v or v == pre[4]:
                check(buf == control, "intact replay")
            result = results[v] = audit(n, v, pre, buf, control, ticks)
            outcomes.append(result)
        a, c = results[33], results[34]
        immediate = traces[33][1:180] == traces[34][1:180] and (
            a["signal13"],
            c["signal13"],
            a["uptake14"],
            c["uptake14"],
            a["energy14"],
            c["energy14"],
        ) == (0, 1, 0, 4, 18, 22)
        strict = (
            a["death"] == 23
            and not c["death"]
            and not any(r["revival"] for r in results.values())
        )
        pairs.append(
            dict(
                seed=n,
                natural=pre[4],
                death_N=results[0]["death"],
                death33=a["death"],
                death34=c["death"],
                immediate=int(immediate),
                strict=int(strict),
            )
        )
        profiles[bool(a["death"]), bool(c["death"])] += 1
    print(profiles, Counter((p["immediate"], p["strict"]) for p in pairs))
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in [("outcomes", outcomes), ("ticks", ticks), ("pairs", pairs)]:
        save(out, name + ".csv", rows)


if __name__ == "__main__":
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
