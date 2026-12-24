"""Reciprocal two-factor test of cell 8 and its environment after tick 576."""

import json
import lzma
import sys
from itertools import product
from pathlib import Path
from distance import twice
from cell_stability_summary import save
from p4_latent import cohort, batch, response, GRID, WAITS
from p4_203 import transition
from time_space import verify, compile_test, STABLE_CODES, check, digest

ARMS = ("none", "Q", "R", "QR", "all")
SPAN = 512 * 180


def sources():
    old = Path("docs/reports/data/p4_latent")
    meta = json.loads((old / "parity.json").read_text())
    pairs = cohort()
    states = list(dict.fromkeys(s for p in pairs.values() for s in p))
    free, info = batch(
        old, old, "free", ((0, s, 0, 0) for s in states), 148 * 1024, False
    )
    check(info == meta["free"], "free")

    def at(s, w):
        return (s + free[s, 0, 0])[148 * w : 148 * (w + 1)]

    jobs = (
        (1, at(s, w), amp, site) for s, w, (amp, site) in product(states, WAITS, GRID)
    )
    grid, info = batch(old, old, "grid", jobs, 512, False)
    check(info == meta["grid"], "grid")
    plan = {}
    for (d, m), pair in pairs.items():
        if m not in (7, 11):
            continue
        src = [at(s, 64) for s in pair]
        check(
            [(s[33], s[72]) for s in src] == [(214, 9), (215, 8)]
            and src[0][140:] == src[1][140:],
            "cut",
        )
        for arm in ARMS:
            for h, s in enumerate(src):
                donor = src[1 - h]
                selected = {
                    "none": (),
                    "Q": (33,),
                    "R": (72,),
                    "QR": (33, 72),
                    "all": range(148),
                }[arm]
                pre = bytes(donor[i] if i in selected else x for i, x in enumerate(s))
                if arm != "all":
                    check(
                        tuple(i for i in range(148) if pre[i] != s[i]) == selected,
                        "fields",
                    )
                plan[d, m, arm, h] = (
                    pre,
                    free[pair[h], 0, 0][64 * 148 : 576 * 148],
                    grid[s, 1, 8],
                )
    check(len(plan) == 40, "plan")
    return plan


def run(root, out, collect):
    plan = sources()
    out.mkdir(parents=True, exist_ok=True)
    if collect:
        verify()
        compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
        lines = twice(root, "p4_local_576", [p.hex() for p, _, _ in plan.values()])
        check(all(len(x) == 4 * SPAN for x in lines), "width")
        raw = bytes.fromhex("".join(lines))
        verify()
        (out / "runs.xz").write_bytes(lzma.compress(raw, preset=2))
        (out / "sha256.txt").write_text(digest(raw) + "\n")
    else:
        raw = lzma.decompress((root / "runs.xz").read_bytes())
        check(digest(raw) == (root / "sha256.txt").read_text().strip(), "archive")
    check(len(raw) == len(plan) * 2 * SPAN, "size")
    traces = {}
    early = []
    for j, (key, (pre, old, prior)) in enumerate(plan.items()):
        d, m, arm, h = key
        paths = [raw[k * SPAN : (k + 1) * SPAN] for k in (2 * j, 2 * j + 1)]
        traces[key] = paths
        check(paths[1][156] == paths[0][156] + 1, "pulse")
        if arm == "none":
            check(
                b"".join(paths[0][i : i + 148] for i in range(0, SPAN, 180)) == old
                and paths[1][32::180] == prior,
                "history",
            )
        if arm == "all":
            check(paths == traces[d, m, "none", 1 - h], "full swap")
        for pulse, path in enumerate(paths):
            prev = pre
            for i in range(0, SPAN, 180):
                row = path[i : i + 180]
                check(
                    row[144:148] == old[i // 180 * 148 + 144 : i // 180 * 148 + 148],
                    "draw",
                )
                for cell in range(16):
                    item = transition(prev, row, cell, 0)
                    if cell == 8 and i < 16 * 180:
                        early.append(
                            dict(
                                delay=d,
                                mask=m,
                                arm=arm,
                                receiver="AB"[h],
                                probe=pulse,
                                tick=577 + i // 180,
                                previous_q=prev[33],
                                previous_pool=prev[72],
                                **item,
                            )
                        )
                prev = row
    effects = []
    for (d, m, arm, h), paths in traces.items():
        if arm not in ("Q", "R", "QR"):
            continue
        # Compare with the same recipient before adding one factor.
        for ref in ("Q", "R") if arm == "QR" else ("none",):
            for probe, path in enumerate(paths):
                control = traces[d, m, ref, h][probe]
                changed = [i for i in range(180) if path[i::180] != control[i::180]]
                row = dict(
                    delay=d,
                    mask=m,
                    receiver="AB"[h],
                    probe=probe,
                    arm=arm,
                    reference=ref,
                    changed_offsets=" ".join(map(str, changed)),
                )
                for field, idx in (("signal", 32), ("reserve", 72), ("uptake", 172)):
                    times = [
                        t
                        for t, (a, b) in enumerate(
                            zip(path[idx::180], control[idx::180]), 577
                        )
                        if a != b
                    ]
                    row[field + "_first"] = times[0] if times else None
                    row[field + "_last"] = times[-1] if times else None
                    row[field + "_count"] = len(times)
                effects.append(row)
    save(out, "effects.csv", effects)
    rows, interactions = [], []
    for d, m, bit in product((1, 3), (7, 11), (False, True)):
        label = "bit" if bit else "signal"

        def series(arm, h):
            x, y = traces[d, m, arm, h]
            return response(x[32::180], y[32::180], bit)

        for h in range(2):
            key = dict(delay=d, mask=m, metric=label, receiver="AB"[h])
            own = series("none", h)
            donor = series("none", 1 - h)
            base, q, r, qr = [series(a, h) for a in ARMS[:4]]
            effect = [z - x - y + b for z, x, y, b in zip(qr, q, r, base, strict=True)]
            interactions.append(
                dict(
                    **key,
                    at592=effect[15],
                    ticks=sum(bool(v) for v in effect),
                    first=next((577 + i for i, v in enumerate(effect) if v), None),
                )
            )
            for arm in ARMS:
                x, y = traces[d, m, arm, h]
                test = series(arm, h)
                peer = series(arm, 1 - h)
                rows.append(
                    dict(
                        **key,
                        arm=arm,
                        free592=x[15 * 180 + 32],
                        probe592=y[15 * 180 + 32],
                        response592=test[15],
                        donor592=donor[15],
                        to_donor592=int(test[15] == donor[15] and own[15] != donor[15]),
                        both592=int(
                            test[15] == donor[15]
                            and peer[15] == own[15]
                            and own[15] != donor[15]
                        ),
                        to_donor=int(test == donor),
                        both=int(test == donor and peer == own),
                        classification="donor"
                        if test == donor
                        else "receiver"
                        if test == own
                        else "other",
                        first_diff=next(
                            (
                                577 + i
                                for i, (u, v) in enumerate(zip(test, donor))
                                if u != v
                            ),
                            None,
                        ),
                    )
                )
    save(out, "outcomes.csv", rows)
    save(out, "interactions.csv", interactions)
    save(out, "early.csv", early)


if __name__ == "__main__":
    path = Path(sys.argv[1])
    run(
        path,
        path / "analysis" if len(sys.argv) == 2 else Path(sys.argv[2]),
        len(sys.argv) == 2,
    )
