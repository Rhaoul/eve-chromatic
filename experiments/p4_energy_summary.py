"""Report paired extinction contrasts separately for each original energy."""

import json
import lzma
import sys
from collections import Counter
from pathlib import Path

from cell_stability_summary import save
from p4_energy import ARMS, SOURCE, cohort, decode
from time_space import check, digest


def group(rows):
    counts = Counter(tuple(r[f"t{e}_{v}"] for e, v in ARMS) for r in rows)
    result = dict(
        total=len(rows),
        seeds=len({r["seed"] for r in rows}),
        strict=sum(bool(a) and not (b or c or d) for a, b, c, d in counts.elements()),
        same_final_E5=sum(r["same_final_E5"] for r in rows),
        dates={"/".join(map(str, k)): v for k, v in sorted(counts.items())},
    )
    for name, i, j in [
        ("signal_E4", 0, 1),
        ("signal_E5", 2, 3),
        ("energy_53", 0, 2),
        ("energy_54", 1, 3),
    ]:
        table = dict.fromkeys(("both_live", "induced", "prevented", "both_dead"), 0)
        for k, m in counts.items():
            table[
                ("both_live", "induced", "prevented", "both_dead")[
                    2 * bool(k[i]) + bool(k[j])
                ]
            ] += m
        result[name] = table
    return result


def main(root, out):
    raw = lzma.decompress((root / "runs.txt.xz").read_bytes())
    meta = json.loads((root / "parity.json").read_text())
    check(
        meta["native_sha256"] == digest(raw) and meta["source_sha256"] == SOURCE,
        "inputs",
    )
    trials = []
    profiles = []
    for n, d, e0, N, arms, same in decode(cohort(), raw.decode().splitlines()):
        row = dict(seed=n, d=d, original=e0, N=N)
        for (e, v), r in arms.items():
            trials.append(dict(seed=n, d=d, original=e0, energy=e, value=v, **r))
            row[f"t{e}_{v}"] = r["death"]
        row["strict"] = int(
            bool(row["t4_53"]) and not (row["t4_54"] or row["t5_53"] or row["t5_54"])
        )
        row["same_final_E5"] = int(same)
        profiles.append(row)
    result = {
        str(k): group([r for r in profiles if k == "all" or r["original"] == k])
        for k in ("all", 4, 5)
    }
    check(result["all"]["strict"] == sum(r["strict"] for r in profiles), "profiles")
    out.mkdir(exist_ok=True, parents=True)
    save(out, "arms.csv", trials)
    save(out, "profiles.csv", profiles)
    (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result["all"])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
