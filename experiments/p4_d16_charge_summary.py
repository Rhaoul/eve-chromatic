"""Audit charge swaps and compare outcomes at fixed donor charge."""

import json
import lzma
import sys
from pathlib import Path
from cell_stability_summary import save
from p4_203 import transition
from p4_d16_charge import SEEDS, SOURCE, SPAN, ARMS, archive, check, digest


def audit(n, base, donor, states, buf, ticks):
    pre, control = states[n, base]
    q = states[n, donor][0][1]
    if base == donor:
        check(buf == control, "historical trajectory")
    prev = bytearray(pre)
    prev[1] = q
    key = dict(seed=n, base=base, donor=donor)
    death = revival = take = 0
    for t in range(21, 513):
        pos = (t - 21) * 180
        row = buf[pos : pos + 180]
        item = transition(prev, row, 0, 0)
        for i in range(1, 16):
            transition(prev, row, i, 0)
        ticks.append(
            dict(**key, tick=t, charge_before=prev[1], energy_before=prev[2], **item)
        )
        if t == 21:
            diffusion = item["diffusion"]
        if not take and row[164]:
            take = t
        if not death and row[0] == row[2] == 0:
            death = t
        if death and not revival and (row[0] or row[2]):
            revival = t
        prev = row
    immediate = diffusion == 27 and (buf[0], buf[344]) == (
        (1, 4) if donor == 3 else (0, 0)
    )
    durable = death == (0 if donor == 3 else 22) and not revival
    return dict(
        **key,
        original_charge=pre[1],
        charge20=q,
        energy20=pre[2],
        diffusion21=diffusion,
        signal21=buf[0],
        uptake22=buf[344],
        first_uptake=take,
        death=death,
        revival=revival,
        transient=int(bool(take and death > take)),
        immediate=int(immediate),
        durable=int(durable),
        signal512=prev[0],
        charge512=prev[1],
        energy512=prev[2],
        weight512=prev[3],
        pool512=prev[64],
    )


def analyze(root, out):
    _, states = archive()
    meta = json.loads((root / "parity.json").read_text())
    raw = lzma.decompress((root / "runs.bin.xz").read_bytes())
    check(
        meta["source"] == SOURCE
        and meta["seeds"] == SEEDS
        and list(map(tuple, meta["arms"])) == ARMS
        and digest(raw) == meta["sha256"]
        and len(raw) == len(SEEDS) * 4 * SPAN,
        "archive",
    )
    outcomes, ticks, pairs = [], [], []
    for n in SEEDS:
        traces = {}
        for base, donor in ARMS:
            j = len(outcomes) * SPAN
            buf = traces[base, donor] = raw[j : j + SPAN]
            outcomes.append(audit(n, base, donor, states, buf, ticks))
        for donor in (3, 4):
            a, b = traces[3, donor], traces[4, donor]
            diff = [
                21 + j // 180
                for j in range(0, SPAN, 180)
                if a[j : j + 4] != b[j : j + 4]
            ]
            pairs.append(
                dict(
                    seed=n,
                    donor=donor,
                    first=diff[0] if diff else 0,
                    last=diff[-1] if diff else 0,
                    different_ticks=len(diff),
                    equal512=int(512 not in diff),
                )
            )
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in [("outcomes", outcomes), ("ticks", ticks), ("pairs", pairs)]:
        save(out, name + ".csv", rows)


if __name__ == "__main__":
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
