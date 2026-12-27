"""Cross X and Q at six cuts using the unchanged P4 chain replay."""

import csv
import lzma
import sys
from itertools import combinations
from pathlib import Path
from collections import Counter

from p4_chain_601 import PAIRS, ARMS, field, archive, analyze, run
from cell_stability_summary import save
from time_space import verify, check

CUTS = range(594, 600)
XQ = tuple(i for i in range(64) if i % 4 < 2)
LOCAL = frozenset(i for i in XQ if i // 4 in (6, 7, 9, 10))


def subsets(ids, limit=8):
    for k in range(min(limit, len(ids)) + 1):
        for group in combinations(sorted(ids), k):
            yield frozenset(group)


def name(group):
    return "+".join(field(i) for i in sorted(group)) or "none"


def prepare(paths, five=False):
    jobs = {}
    tests = []
    varied = {}
    groups = {}
    for d, m in PAIRS:
        for n in ARMS[:-1]:
            for t in CUTS:
                if five and (n != 21 or not 596 <= t <= 598):
                    continue
                states = [paths[d, m, k, p][t][:148] for k in (n, 31) for p in (0, 1)]
                diff = frozenset(
                    i
                    for i in XQ
                    if any(states[p][i] != states[p + 2][i] for p in (0, 1))
                )
                check(varied.setdefault((n, t), diff) == diff, "pair fields")
                choices = dict.fromkeys(
                    list(subsets(diff, 4)) + list(subsets(diff & LOCAL))
                )
                if five:
                    choices = {
                        g: None for g in choices if len(g) <= 1 or g == diff & {28, 36}
                    }
                    choices.update(
                        dict.fromkeys(map(frozenset, combinations(sorted(diff), 5)))
                    )
                for group in [*choices, None]:
                    label = "ring" if group is None else name(group)
                    ids = range(80) if group is None else group
                    groups[label] = group
                    keys = []
                    for j, a in enumerate(states):
                        b = states[j ^ 2]
                        state = bytearray(a)
                        for i in ids:
                            state[i] = b[i]
                        check(
                            all(
                                x == (b[i] if i in ids else a[i])
                                for i, x in enumerate(state)
                            ),
                            "swap",
                        )
                        key = t, 0, bytes(state)
                        jobs.setdefault(key, len(jobs))
                        keys.append(key)
                    tests.append((d, m, n, t, label, keys))
    return jobs, tests, varied, groups


def summarize(out, varied, groups):
    control = {}
    with open("docs/reports/data/p4_chain_601/swaps.csv") as f:
        for row in csv.DictReader(f):
            control[tuple(list(row.values())[:5])] = list(row.values())[5:]
    outcomes = Counter()
    wins = {(n, t): Counter() for n in ARMS[:-1] for t in CUTS}
    count = 0
    file = out / "swaps.csv"
    with file.open() as f:
        for row in csv.DictReader(f):
            d, m, n, t, label = list(row.values())[:5]
            n, t = int(n), int(t)
            diff = varied[n, t]
            group = groups[label]
            labels = [label]
            if group == diff & {28, 36}:
                labels.append("pair")
            for ref in labels:
                key = d, m, str(n), str(t), ref
                if ref in ("pair", "none", "ring") or len(group) == 1:
                    check(control[key] == list(row.values())[5:], "historic")
                    count += 1
            if label == "ring":
                check(row["both"] == "1", "positive")
                continue
            outcomes[
                row["fix"], row["reverse"], row["fix_raw"], row["reverse_raw"]
            ] += 1
            if row["both"] == "1":
                wins[n, t][group] += 1
    print(count, "controls", outcomes)
    minima = []
    summary = []
    for n in ARMS[:-1]:
        common = set(subsets(LOCAL))
        for t in [*CUTS, "all"]:
            if t == "all":
                success = common
                local = common
                ids = LOCAL
            else:
                success = {g for g, v in wins[n, t].items() if v == len(PAIRS)}
                ids = varied[n, t] & LOCAL
                local = {g for g in success if g <= LOCAL}
                common = {g for g in common if g & ids in local}
            size = min(map(len, success), default=None)
            minimal = {g for g in local if not any(h < g for h in local)}
            smallest = {g for g in success if len(g) == size}
            losses = sum((g | {i}) not in local for g in local for i in ids - g)
            summary.append(
                dict(
                    branch=n,
                    cut=t,
                    size=size,
                    smallest=len(smallest),
                    local_wins=len(local),
                    local_tests=2 ** len(ids),
                    losses=losses,
                )
            )
            for g in sorted(minimal | smallest, key=lambda g: (len(g), name(g))):
                minima.append(
                    dict(
                        branch=n,
                        cut=t,
                        fields=name(g),
                        size=len(g),
                        smallest=int(g in smallest),
                        local_minimal=int(g in minimal),
                    )
                )
    save(out, "summary.csv", summary)
    save(out, "minima.csv", minima)
    (out / "swaps.csv.xz").write_bytes(lzma.compress(file.read_bytes(), preset=2))


if __name__ == "__main__":
    verify()
    paths, _ = archive()
    jobs, tests, varied, groups = prepare(paths)
    root = Path(sys.argv[1])
    if len(sys.argv) == 2:
        root = out = run(root, jobs)
    else:
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
    analyze(root, out, paths, jobs, tests)
    summarize(out, varied, groups)
    verify()
