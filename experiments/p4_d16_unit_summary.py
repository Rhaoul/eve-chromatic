"""Compare adjacent fixed charges and audit historical overlaps."""

import json
import lzma
import sys
from pathlib import Path
from cell_stability_summary import save
from p4_203 import transition
from p4_d16_charge import ARMS as PREVIOUS
from p4_d16_unit import SEEDS, SOURCE, SPAN, ARMS, archive, check, digest


def audit(n, base, q, states, buf, ticks, old, j):
    pre = states[n, base][0]
    donor = 3 if q == 107 else 4
    old_q = states[n, donor][0][1]
    check(old_q // 4 == q // 4, "historical quotient")
    control = old[j : j + SPAN]
    if q == old_q:
        check(buf == control, "historical trajectory")
    prev = bytearray(pre)
    prev[1] = q
    key = dict(seed=n, base=base, charge20=q)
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
        previous_charge=old_q,
        reproduced=int(old_q == q),
        first_signal_diff=next(
            (21 + i // 180 for i in range(0, SPAN, 180) if buf[i] != control[i]), 0
        ),
        first_noncharge_diff=next(
            (
                21 + i // 180
                for i in range(0, SPAN, 180)
                if buf[i] != control[i]
                or buf[i + 2 : i + 180] != control[i + 2 : i + 180]
            ),
            0,
        ),
        equal_final_state=int(buf[-180:-32] == control[-180:-32]),
        previous_death=next(
            (
                21 + i // 180
                for i in range(0, SPAN, 180)
                if control[i] == control[i + 2] == 0
            ),
            0,
        ),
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
    history = Path("docs/reports/data/p4_d16_charge")
    old = lzma.decompress((history / "runs.bin.xz").read_bytes())
    prior = json.loads((history / "parity.json").read_text())
    check(
        digest(old) == SOURCE
        and prior["seeds"] == SEEDS
        and list(map(tuple, prior["arms"])) == PREVIOUS,
        "historical layout",
    )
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
        for base, charge in ARMS:
            j = len(outcomes) * SPAN
            buf = traces[base, charge] = raw[j : j + SPAN]
            outcomes.append(audit(n, base, charge, states, buf, ticks, old, j))
        for charge in (107, 108):
            a, b = traces[3, charge], traces[4, charge]
            diff = [
                21 + j // 180
                for j in range(0, SPAN, 180)
                if a[j : j + 4] != b[j : j + 4]
            ]
            pairs.append(
                dict(
                    seed=n,
                    charge20=charge,
                    first=diff[0] if diff else 0,
                    last=diff[-1] if diff else 0,
                    different_ticks=len(diff),
                    equal512=int(512 not in diff),
                )
            )
    check(sum(r["reproduced"] for r in outcomes) == 24, "historical coverage")
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in [("outcomes", outcomes), ("ticks", ticks), ("pairs", pairs)]:
        save(out, name + ".csv", rows)


if __name__ == "__main__":
    analyze(Path(sys.argv[1]), Path(sys.argv[2]))
