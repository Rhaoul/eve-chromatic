"""Restore only X7 after 598 in the two signed transfers into arm 29."""

import sys
import lzma
from pathlib import Path
from itertools import product

from cell_stability_summary import save
from p4_chain_601 import archive, PAIRS, run
from p4_cross_601 import prepare
from p4_relay_597 import SHA, plan, unpack, audit
from time_space import verify, check, digest

SOURCE = "14b9ab70129d73c7d9c897e41dac0fc857299300de6edff2c341a02b9613bfce"


def design():
    paths, _ = archive()
    data = Path("docs/reports/data")
    old = unpack(data / "p4_cross_601", prepare(paths)[0], SHA)
    previous, tests, _ = plan(paths, old)
    tracks = unpack(data / "p4_relay_597", previous, SOURCE)
    refs = {}
    jobs = {}
    ids = {}
    for d, m, n, t, kind, label, keys, _ in tests:
        if (n, t, kind) != (29, 597, "signed") or label not in ("X7+", "X7-"):
            continue
        check([paths[d, m, 31, p][601][32] for p in (0, 1)] == [24, 23], "target")
        for p, key in enumerate(keys[:2]):
            track = tracks[key]
            pre = track[:148]
            check(len(track) == 720 and track[-148] == 23, "reference")
            if not p:
                check(
                    pre[28] == 84 and pre[24] == (71 if label == "X7+" else 70), "free"
                )
            for restore in (0, 1):
                state = pre[:28] + bytes([83]) + pre[29:] if restore else pre
                changed = {i for i in range(148) if pre[i] != state[i]}
                check(
                    changed == ({28} if restore and pre[28] != 83 else set()),
                    "single byte",
                )
                k = 598, 0, state
                ids[d, m, label, p, restore] = k
                jobs.setdefault(k, len(jobs))
                if not restore:
                    refs[k] = track[180:]
    check(len(ids) == len(PAIRS) * 8, "design")
    return jobs, refs, ids


def analyze(root, out, jobs, refs, ids):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(
        len(raw) == 540 * len(jobs)
        and digest(raw) == (root / "sha256.txt").read_text().strip(),
        "archive",
    )
    tracks = {k: raw[i * 540 : (i + 1) * 540] for k, i in jobs.items()}
    audit(tracks, refs, out)
    results = []
    for d, m in PAIRS:
        for label, free, probe in product(("X7+", "X7-"), range(2), range(2)):
            row = dict(delay=d, mask=m, sign=label, free=free, probe=probe)
            values = []
            for p, flag in enumerate((free, probe)):
                base = ids[d, m, label, p, 0]
                k = ids[d, m, label, p, flag]
                path = tracks[k]
                row[f"job{p}"] = jobs[k]
                row[f"initial_X7_{p}"] = base[2][28]
                for i, t in enumerate(range(598, 602)):
                    state = k[2] if not i else path[180 * (i - 1) : 180 * i]
                    if i:
                        check(
                            state[144:148]
                            == refs[base][180 * (i - 1) + 144 : 180 * (i - 1) + 148],
                            "rng",
                        )
                    for cell in (6, 7, 8):
                        row[f"X{cell}_{t}_{p}"] = state[cell * 4]
                values.append(path[-148])
            diff = values[1] - values[0]
            row.update(
                response=diff, match=int(diff == -1), raw=int(values == [24, 23])
            )
            results.append(row)
    save(out, "outcomes.csv", results)


if __name__ == "__main__":
    verify()
    jobs, refs, ids = design()
    root = Path(sys.argv[1])
    if len(sys.argv) == 2:
        root = out = run(root, jobs)
    else:
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
    analyze(root, out, jobs, refs, ids)
    verify()
