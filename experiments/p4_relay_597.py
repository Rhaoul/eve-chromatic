"""Replay natural transfers, signed contrasts and second substitutions at 597."""

import lzma
import sys
from pathlib import Path
from itertools import product
from collections import Counter
from cell_stability_summary import save
from p4_chain_601 import archive, PAIRS, run, field, delta
from p4_cross_601 import prepare, subsets, name
from p4_203 import transition
from time_space import verify, check, digest

SHA = "b776a7426af031092aad9fcd3dede7f4f826e11b99a3ed4fee244fe397e48af0"
SIDES = {29: ((24, 28),), 23: ((40, 36),), 21: ((24, 28), (40, 36))}


def unpack(root, jobs, sha):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(digest(raw) == sha, "archive")
    offset = 0
    tracks = {}
    for key in jobs:
        t = key[0]
        end = offset + 180 * (601 - t)
        if t in (596, 597):
            tracks[key] = raw[offset:end]
        offset = end
    check(offset == len(raw), "length")
    return tracks


def swap(a, b, ids):
    s = bytearray(a[:148])
    for i in ids:
        s[i] = b[i]
    check(all(x == (b[i] if i in ids else a[i]) for i, x in enumerate(s)), "swap")
    return bytes(s)


def plan(paths, old):
    jobs = {}
    tests = []
    controls = {}
    for d, m in PAIRS:
        for n, sides in SIDES.items():
            far, near = map(frozenset, zip(*sides))
            q = frozenset(i + 1 for i in near | far)
            for t in (596, 597):
                states = [paths[d, m, k, p][t] for k in (n, 31) for p in (0, 1)]
                for ids in subsets(q | near | far):
                    keys = []
                    for j, a in enumerate(states):
                        key = t, 0, swap(a, states[j ^ 2], ids)
                        jobs[key] = None
                        controls[key] = old[key]
                        keys.append(key)
                    tests.append((d, m, n, t, "natural", name(ids), keys, None))
                if t == 596:
                    continue
                for signals, sign in product((near, far), (1, -1)):
                    keys = []
                    for j, a in enumerate(states):
                        s = bytearray(swap(a, states[j ^ 2], q))
                        u, v = [paths[d, m, k, j % 2][596] for k in (n, 31)]
                        for i in signals:
                            s[i] += sign * (v[i] - u[i]) * (1 if j < 2 else -1)
                        check(
                            all(
                                s[i]
                                == a[i]
                                + sign
                                * (
                                    paths[d, m, (31, n)[j // 2], j % 2][596][i]
                                    - paths[d, m, (n, 31)[j // 2], j % 2][596][i]
                                )
                                for i in signals
                            ),
                            "contrast",
                        )
                        key = t, 0, bytes(s)
                        jobs[key] = None
                        keys.append(key)
                    tests.append(
                        (
                            d,
                            m,
                            n,
                            t,
                            "signed",
                            name(signals) + ("+" if sign == 1 else "-"),
                            keys,
                            None,
                        )
                    )
            if n == 21:
                continue
            for (dest, src), signal in product(((n, 31), (31, n)), (near, far)):
                refs = [
                    old[
                        596,
                        0,
                        swap(paths[d, m, dest, p][596], paths[d, m, src, p][596], ids),
                    ]
                    for ids in (q, q | signal)
                    for p in (0, 1)
                ]
                groups = {"none": (), "pair": near | far, "ring": range(80)}
                groups.update(
                    {
                        field(i): (i,)
                        for i in range(80)
                        if any(refs[p][i] != refs[p + 2][i] for p in (0, 1))
                    }
                )
                for label, ids in groups.items():
                    keys = []
                    for j, a in enumerate(refs):
                        key = 597, 0, swap(a, refs[j ^ 2], ids)
                        if label == "none":
                            controls[key] = a[180:]
                        jobs[key] = None
                        keys.append(key)
                    tests.append(
                        (d, m, n, 597, f"to{dest}_{name(signal)}", label, keys, refs)
                    )
    return jobs, tests, controls


def audit(tracks, controls, out):
    for k, v in controls.items():
        check(tracks[k] == v, "history")
    rows = []
    for idx, ((cut, _, prev), track) in enumerate(tracks.items()):
        for j in range(0, len(track), 180):
            row = track[j : j + 180]
            for i in range(16):
                item = transition(prev, row, i, 0)
                if i in range(6, 11):
                    x, q, e, w = prev[4 * i : 4 * i + 4]
                    rows.append(
                        dict(
                            job=idx,
                            tick=cut + 1 + j // 180,
                            cell=i,
                            x=x,
                            q=q,
                            e=e,
                            w=w,
                            mix=item["left"] * w + item["right"] * (64 - w) + 64 * x,
                            **item,
                        )
                    )
            prev = row
    save(out, "terms.csv", rows)
    (out / "terms.csv.xz").write_bytes(
        lzma.compress((out / "terms.csv").read_bytes(), preset=2)
    )
    print(
        len(tracks),
        "runs",
        len(controls),
        "controls",
        16 * len(rows) // 5,
        "cell steps",
    )


def summarize(out, paths, tracks, tests):
    rows = []
    indices = {k: i for i, k in enumerate(tracks)}
    counts = Counter()
    for d, m, n, t, kind, label, keys, refs in tests:
        ref = (
            [r[-148] for r in refs]
            if refs
            else [paths[d, m, k, p][601][32] for k in (n, 31) for p in (0, 1)]
        )
        record = dict(delay=d, mask=m, branch=n, cut=t, kind=kind, exchange=label)
        for j, tag in ((0, "fix"), (2, "reverse")):
            own = ref[j : j + 2]
            target = ref[j ^ 2 : (j ^ 2) + 2]
            values = []
            for p in range(2):
                k = keys[j + p]
                track = tracks[k]
                check(
                    all(
                        track[i + 144 : i + 148]
                        == paths[d, m, n, p][t + 1 + i // 180][144:148]
                        for i in range(0, len(track), 180)
                    ),
                    "rng",
                )
                record[tag + str(p)] = indices[k]
                values.append(track[-148])
            record[tag + "_free"], record[tag + "_probe"] = values
            record[tag + "_own"] = delta(own)
            record[tag + "_target"] = delta(target)
            record[tag + "_raw"] = int(values == target)
            record[tag] = (
                "equal"
                if delta(own) == delta(target)
                else "source"
                if delta(values) == delta(target)
                else "own"
                if delta(values) == delta(own)
                else "other"
            )
        record["both"] = int(record["fix"] == record["reverse"] == "source")
        counts[kind.split("_")[0], record["fix"], record["reverse"]] += 1
        rows.append(record)
    save(out, "outcomes.csv", rows)
    print(len(rows), counts)


if __name__ == "__main__":
    verify()
    paths, _ = archive()
    old = unpack(Path("docs/reports/data/p4_cross_601"), prepare(paths)[0], SHA)
    jobs, tests, controls = plan(paths, old)
    root = Path(sys.argv[1])
    if len(sys.argv) == 2:
        root = out = run(root, jobs)
    else:
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
    tracks = unpack(root, jobs, (root / "sha256.txt").read_text().strip())
    audit(tracks, controls, out)
    summarize(out, paths, tracks, tests)
    verify()
