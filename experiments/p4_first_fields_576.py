"""Factorial exchange of five bytes after 576. Reuse the audited host bench."""

import lzma
import sys
from pathlib import Path
from itertools import product

from cell_stability_summary import save
from p4_latent import response
from p4_neighbours_576 import PAIRS, SPAN, audit, collect, design
from time_space import check, digest

SOURCE = "3fd878e7194976e0375b9a9b053defe5af928e6dbb9212785c9aba20273d416c"
FIELDS = {"Q8": 33, "X7": 28, "Q7": 29, "X9": 36, "Q9": 37}
OLD = dict(
    zip(
        (0, 1, 6, 7, 24, 25, 30, 31, 32),
        ("none", "Q", "L", "QL", "R", "QR", "LR", "QLR", "all"),
    )
)


def arm(n):
    return OLD.get(n, str(n))


def prepare():
    old, _ = design()
    history = lzma.decompress(
        Path("docs/reports/data/p4_neighbours_576/runs.xz").read_bytes()
    )
    check(digest(history) == SOURCE and len(history) == len(old) * 2 * SPAN, "history")
    controls = {
        key: history[i * 2 * SPAN : (i + 1) * 2 * SPAN] for i, key in enumerate(old)
    }
    plan = {}
    for d, m in PAIRS:
        for n, h in product(range(33), range(2)):
            base = old[d, m, "none", h]
            donor = old[d, m, "none", 1 - h]
            indices = {j for b, j in enumerate(FIELDS.values()) if n & (1 << b)}
            state = (
                donor
                if n == 32
                else bytes(donor[j] if j in indices else v for j, v in enumerate(base))
            )
            if n != 32:
                check(
                    {j for j in range(148) if state[j] != base[j]} == indices,
                    "changed bytes",
                )
            key = d, m, arm(n), h
            if n in OLD:
                check(old[key] == state, "historical start")
            plan[key] = state
    return plan, controls


def measures(paths):
    free, probe = (path[32::180] for path in paths)
    sig = response(free, probe, False)
    bit = response(free, probe, True)
    return dict(
        signal=sig,
        bit=bit,
        raw=tuple(zip(free, probe)),
        signal580=sig[3:4],
        bit592=bit[15:16],
    )


def analyze(root, out, plan, controls):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(
        digest(raw) == (root / "sha256.txt").read_text().strip()
        and len(raw) == len(plan) * 2 * SPAN,
        "archive",
    )
    traces, _ = audit(raw, plan, controls)
    for key, expected in controls.items():
        check(b"".join(traces[key]) == expected, "historical trajectory")
    results = {key: measures(paths) for key, paths in traces.items()}
    outcomes = []
    wins = {}
    for d, m in PAIRS:
        for n, h in product(range(33), range(2)):
            for metric, test in results[d, m, arm(n), h].items():
                donor = results[d, m, "none", 1 - h][metric]
                own = results[d, m, "none", h][metric]
                check(own != donor, "distinct controls")
                start = {"signal580": 580, "bit592": 592}.get(metric, 577)
                diffs = [
                    i for i, (x, y) in enumerate(zip(test, donor), start) if x != y
                ]
                wins[d, m, n, h, metric] = not diffs
                outcomes.append(
                    dict(
                        delay=d,
                        mask=m,
                        exchange=n,
                        receiver="AB"[h],
                        metric=metric,
                        match="donor"
                        if not diffs
                        else "receiver"
                        if test == own
                        else "other",
                        first=diffs[0] if diffs else None,
                        discordant=len(diffs),
                    )
                )
    rows = []
    for group in [[p] for p in PAIRS] + [PAIRS]:
        d, m = group[0] if len(group) == 1 else ("all", "all")
        for metric in next(iter(results.values())):
            for direction, sides in (
                ("B_to_A", [0]),
                ("A_to_B", [1]),
                ("both", [0, 1]),
            ):
                success = {
                    n
                    for n in range(32)
                    if all(
                        wins[a, b, n, h, metric] for (a, b), h in product(group, sides)
                    )
                }
                for n in range(32):
                    fields = [name for i, name in enumerate(FIELDS) if n & (1 << i)]
                    rows.append(
                        dict(
                            delay=d,
                            mask=m,
                            metric=metric,
                            direction=direction,
                            exchange=n,
                            fields="+".join(fields) or "none",
                            size=len(fields),
                            success=int(n in success),
                            minimal=int(
                                n in success
                                and not any(k != n and k & n == k for k in success)
                            ),
                            failed_supersets=sum(
                                k != n and k & n == n and k not in success
                                for k in range(32)
                            ),
                        )
                    )
    out.mkdir(parents=True, exist_ok=True)
    save(out, "outcomes.csv", outcomes)
    save(out, "subsets.csv", rows)


if __name__ == "__main__":
    plan, controls = prepare()
    path = Path(sys.argv[1])
    if len(sys.argv) == 2:
        out = collect(path, plan)
        analyze(out, out, plan, controls)
    else:
        analyze(path, Path(sys.argv[2]), plan, controls)
