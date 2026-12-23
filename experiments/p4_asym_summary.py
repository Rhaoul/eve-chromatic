"""Audit P4 transitions and separate directional effects from extinction."""

import json
import lzma
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from cell_stability_summary import save
from p4_203 import transition
from p4_asym import grid
from time_space import check, digest

PAIRS = {"L": (53, 51), "R": (51, 53), "B": (52, 52)}


def decode(root):
    meta = json.loads((root / "parity.json").read_text())
    check(len(meta["hashes"]) == 8, "lots")
    for lot, sha in enumerate(meta["hashes"]):
        raw = lzma.decompress((root / f"{lot + 1:02d}.txt.xz").read_bytes())
        check(digest(raw) == sha, "archive")
        lines = iter(raw.splitlines())
        for n, d, i in grid(lot):
            if i == 0:
                batch = [next(lines).split() for _ in range(16)]
                inputs = bytes(int(f[6]) for f in batch)
                takes = bytes(int(f[7]) for f in batch)
                pre = bytes.fromhex(batch[0][5].decode())
                check(inputs[0] == 128 * int(d == 22) and len(pre) == 148, "input")
            f = batch[i]
            check(
                tuple(map(int, f[:3])) == (n, d, i) and pre.hex() == f[5].decode(),
                "trial",
            )
            j = i * 4
            x, q, e, w = pre[j : j + 4]
            r = dict(
                seed=n,
                d=d,
                cell=i,
                state=digest(pre),
                x=x,
                q=q,
                e=e,
                w=w,
                offset=abs(w - 32),
                pool=pre[64 + i],
                stim=inputs[i],
                parity=x % 2,
                profile=int((x, q, e, pre[64 + i], inputs[i]) == (0, 103, 4, 64, 0)),
                natural=int(f[3]),
                natural0=int(f[4]),
            )
            starts = {}
            finals = {}
            for k, (name, (left, right)) in enumerate(PAIRS.items()):
                stim, take, after, end, end0, final = f[6 + 6 * k : 12 + 6 * k]
                check(
                    (int(stim), int(take)) == (inputs[i], takes[i]), "input and uptake"
                )
                row = bytes.fromhex(after.decode()) + inputs + takes
                starts[name] = row[:148]
                finals[name] = last = bytes.fromhex(final.decode())
                check(len(row) == 180 and len(last) == 148, "shape")
                reads = bytearray(pre)
                reads[(j - 4) % 64] = left
                reads[(j + 4) % 64] = right
                for target in range(16):
                    local = transition(reads if target == i else pre, row, target, 0)
                    if target == i:
                        r["diff_" + name] = local["diffusion"]
                        r["x_" + name] = local["signal"]
                r["formula_" + name] = (left * w + right * (64 - w) + 64 * x) // 128
                r["death_" + name] = int(end)
                r["death0_" + name] = int(end0)
                r["final_x_" + name] = last[j]
                r["final_e_" + name] = last[j + 2]
                for pos, date, ref in [
                    (j, int(end), r["natural"]),
                    (0, int(end0), r["natural0"]),
                ]:
                    check(
                        bool(date) == (last[pos] == last[pos + 2] == 0)
                        and 0 <= date <= 512,
                        "terminal",
                    )
                    check((0 < date <= 23) == (row[pos] == row[pos + 2] == 0), "early")
                    if 0 < ref < 23:
                        check(date == ref, "prior")
            for (a, b), first in zip(
                combinations(PAIRS, 2), map(int, f[24:]), strict=True
            ):
                check(first == (23 if starts[a] != starts[b] else 0), "determinism")
                r["first_" + a + b] = first
                r["equal512_" + a + b] = int(finals[a] == finals[b])
            for field in ("formula", "diff", "x", "death", "death0"):
                r["different_" + field] = int(
                    len({r[field + "_" + a] for a in PAIRS}) > 1
                )
            r["different_survival"] = int(
                len({bool(r["death_" + a]) for a in PAIRS}) > 1
            )
            r["identical"] = int(len(set(starts.values())) == 1)
            r["equal512"] = int(len(set(finals.values())) == 1)
            r["same_cell512"] = int(len({v[j : j + 4] for v in finals.values()}) == 1)
            check(not r["identical"] or r["equal512"], "final equality")
            yield r
        check(next(lines, None) is None, "trailing data")


def summarize(rows):
    result = dict(
        total=len(rows),
        seeds=len({r["seed"] for r in rows}),
        states=len({r["state"] for r in rows}),
        state_cells=len({(r["state"], r["cell"]) for r in rows}),
    )
    for field in (
        "different_formula",
        "different_diff",
        "different_x",
        "different_death",
        "different_survival",
        "different_death0",
        "identical",
        "equal512",
        "same_cell512",
    ):
        result[field] = sum(r[field] for r in rows)
    result["diverged_then_equal"] = result["equal512"] - result["identical"]
    for a, b in combinations(PAIRS, 2):
        result["diverged_" + a + b] = sum(bool(r["first_" + a + b]) for r in rows)
        result["equal512_" + a + b] = sum(r["equal512_" + a + b] for r in rows)
    return result


def effects(rows):
    data = []
    for group in ("asym", "balanced"):
        part = [r for r in rows if (r["w"] != 32) == (group == "asym")]
        for label in (
            ["L", "R", "B", "heavy", "light"] if group == "asym" else list(PAIRS)
        ):
            diffs = []
            for r in part:
                a = (
                    label
                    if label in PAIRS
                    else ("L" if (r["w"] > 32) == (label == "heavy") else "R")
                )
                diffs.append((r, a))
            item = dict(
                group=group,
                arm=label,
                total=len(part),
                lower_signal=sum(r["x_" + a] < r["x_B"] for r, a in diffs),
                higher_signal=sum(r["x_" + a] > r["x_B"] for r, a in diffs),
                diverged_vs_B=sum(
                    bool(r["first_" + a + "B"]) for r, a in diffs if a != "B"
                ),
                equal512_vs_B=sum(
                    a == "B" or r["equal512_" + a + "B"] for r, a in diffs
                ),
            )
            for suffix in ("", "0"):
                field = "death" + suffix + "_"
                ref = "natural" + suffix
                item["dead" + suffix] = sum(bool(r[field + a]) for r, a in diffs)
                item["prevented" + suffix] = sum(
                    bool(r[ref]) and not r[field + a] for r, a in diffs
                )
                item["induced" + suffix] = sum(
                    not r[ref] and bool(r[field + a]) for r, a in diffs
                )
            data.append(item)
    return data


def main(root, out):
    rows = list(decode(root))
    out.mkdir(exist_ok=True, parents=True)
    save(out, "trials.csv", rows)
    save(out, "effects.csv", effects(rows))
    groups = {
        "asym": [r for r in rows if r["offset"]],
        "balanced": [r for r in rows if not r["offset"]],
    }
    summary = []
    for group, part in groups.items():
        for subset in ("all", "even", "odd", "profile"):
            selected = [
                r
                for r in part
                if subset == "all"
                or (subset == "profile" and r["profile"])
                or (subset in ("even", "odd") and r["parity"] == int(subset == "odd"))
            ]
            summary.append(dict(group=group, subset=subset, **summarize(selected)))
    save(out, "summary.csv", summary)
    for label, fields in (
        ("positions", ("cell", "w")),
        ("weights", ("w",)),
        ("offsets", ("offset", "parity")),
    ):
        by = defaultdict(list)
        for r in rows:
            by[tuple(r[f] for f in fields)].append(r)
        save(
            out,
            label + ".csv",
            [dict(zip(fields, k), **summarize(by[k])) for k in sorted(by)],
        )
    print(summary[0])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
