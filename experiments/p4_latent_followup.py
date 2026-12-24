"""Selected checks at 518 and 592. These cases are not a fresh cohort."""

import sys
import json
from pathlib import Path
from p4_latent import cohort, batch, exchanges, response, GRID, WAITS
from time_space import verify, compile_test, STABLE_CODES, check
from cell_stability_summary import save
from itertools import product


def run(root, out, collect):
    pairs = cohort()
    old = Path("docs/reports/data/p4_latent")
    meta = json.loads((old / "parity.json").read_text())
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
    if collect:
        verify()
        root.mkdir(parents=True)
        compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    out.mkdir(parents=True, exist_ok=True)
    source = out if collect else root
    metadata = {}
    plan = []
    for (d, m), (a, b) in pairs.items():
        if m not in (7, 11):
            continue
        j = 41 if m == 7 else 25
        for wait, cut, amp in ((0, 0, 4), (64, 0, 1), (64, 64, 1)):
            u, v = at(a, cut), at(b, cut)
            swaps = {name: (x, y) for name, x, y in exchanges(u, v)}
            for name, (x, y) in [
                ("none", (u, v)),
                ("charge", swaps.get(f"byte{j}", (u, v))),
                ("mirror", swaps.get(f"byte{66 - j}", (u, v))),
                ("all", (v, u)),
            ]:
                plan.append((d, m, a, b, wait, cut, amp, name, x, y))
    jobs = ((0, s, 0, 0) for *_, x, y in plan for s in (x, y))
    paths, metadata["paths"] = batch(root, source, "paths", jobs, 148 * 1024, collect)

    def state(s, w):
        return (s + paths[s, 0, 0])[148 * w : 148 * (w + 1)]

    jobs = (
        (1, state(s, w - c), amp, 8)
        for _, _, _, _, w, c, amp, _, x, y in plan
        for s in (x, y)
    )
    probes, metadata["probes"] = batch(root, source, "probes", jobs, 512, collect)
    rows = []
    for d, m, a, b, w, c, amp, name, x, y in plan:
        bit = bool(w)
        k = 15 if bit else 5
        ref = [
            response(
                free[s, 0, 0][148 * w + 32 : 148 * (w + 512) : 148],
                grid[at(s, w), amp, 8],
                bit,
            )
            for s in (a, b)
        ]
        test = [
            response(
                paths[s, 0, 0][148 * (w - c) + 32 : 148 * (w - c + 512) : 148],
                probes[state(s, w - c), amp, 8],
                bit,
            )
            for s in (x, y)
        ]
        check(ref[0][k] != ref[1][k], "informative")
        if name in ("none", "all"):
            check(test == (ref if name == "none" else ref[::-1]), "reference")
        rows.append(
            dict(
                delay=d,
                mask=m,
                probe=513 + w,
                amp=amp,
                exchange=512 + c,
                group=name,
                changed=int(x != at(a, c)),
                metric="bit" if bit else "signal",
                tick=513 + w + k,
                ref_A=ref[0][k],
                ref_B=ref[1][k],
                test_A=test[0][k],
                test_B=test[1][k],
                both_tick=int([s[k] for s in test] == [s[k] for s in ref[::-1]]),
                both_full=int(test == ref[::-1]),
            )
        )
    if collect:
        verify()
        (out / "parity.json").write_text(json.dumps(metadata, indent=2) + "\n")
    else:
        check(metadata == json.loads((root / "parity.json").read_text()), "archive")
    save(out, "followup.csv", rows)


if __name__ == "__main__":
    path = Path(sys.argv[1])
    run(
        path,
        path / "analysis" if len(sys.argv) == 2 else Path(sys.argv[2]),
        len(sys.argv) == 2,
    )
