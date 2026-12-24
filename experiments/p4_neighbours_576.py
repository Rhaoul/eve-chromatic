"""Paired factorial exchange after tick 576 with the archived C99 driver."""

import lzma
import sys
from itertools import product
from pathlib import Path

from cell_stability_summary import save
from distance import twice
from p4_203 import transition
from p4_latent import response
from p4_local_576 import SPAN, sources
from time_space import STABLE_CODES, check, compile_test, digest, verify

SOURCE = "e99fd0ebb0f6caa8d12ec9ffeb7e103db00eca1c954130a75898c86f01d59cdf"
ARMS = ("none", "Q", "L", "QL", "R", "QR", "LR", "QLR", "all")
PAIRS = list(product((1, 3), (7, 11)))


def design():
    history = lzma.decompress(
        Path("docs/reports/data/p4_local_576/runs.xz").read_bytes()
    )
    original = sources()
    check(
        digest(history) == SOURCE and len(history) == len(original) * 2 * SPAN,
        "history",
    )
    controls = {
        key: history[i * 2 * SPAN : (i + 1) * 2 * SPAN]
        for i, key in enumerate(original)
    }
    plan = {}
    for d, m in PAIRS:
        src = [original[d, m, "none", h][0] for h in range(2)]
        for arm, h in product(ARMS, range(2)):
            base, donor = src[h], src[1 - h]
            state = bytearray(base)
            if arm == "all":
                state[:] = donor
            else:
                if "Q" in arm:
                    state[33] = donor[33]
                if "L" in arm:
                    state[28:32] = donor[28:32]
                if "R" in arm:
                    state[36:40] = donor[36:40]
            for j in range(148):
                field = {7: "L", 9: "R"}.get(j // 4, "Q" if j == 33 else "-")
                check(
                    state[j] == (donor[j] if arm == "all" or field in arm else base[j]),
                    "exchange",
                )
            plan[d, m, arm, h] = bytes(state)
    return plan, controls


def collect(root, plan):
    verify()
    root.mkdir(parents=True)
    compile_test(root, STABLE_CODES, crossed=True, abc_first=779001)
    lines = twice(root, "p4_local_576", [s.hex() for s in plan.values()])
    check(all(len(x) == 4 * SPAN for x in lines), "width")
    raw = bytes.fromhex("".join(lines))
    verify()
    out = root / "analysis"
    out.mkdir()
    (out / "runs.xz").write_bytes(lzma.compress(raw, preset=2))
    (out / "sha256.txt").write_text(digest(raw) + "\n")
    return out


def audit(raw, plan, controls):
    traces = {}
    early = []
    for j, (key, pre) in enumerate(plan.items()):
        d, m, arm, h = key
        block = raw[j * 2 * SPAN : (j + 1) * 2 * SPAN]
        if arm in ("none", "Q", "all"):
            check(block == controls[key], "historical control")
        paths = (block[:SPAN], block[SPAN:])
        check(paths[1][156] == paths[0][156] + 1, "pulse")
        if arm == "all":
            check(paths == traces[d, m, "none", 1 - h], "full swap")
        traces[key] = paths
        for pulse, path in enumerate(paths):
            prev = pre
            for offset in range(0, SPAN, 180):
                t = 577 + offset // 180
                row = path[offset : offset + 180]
                check(
                    row[144:148]
                    == controls[d, m, "none", 0][offset + 144 : offset + 148],
                    "RNG",
                )
                for i in range(16):
                    item = transition(prev, row, i, 0)
                    if i == 8 and t <= 592:
                        early.append(
                            dict(
                                delay=d,
                                mask=m,
                                arm=arm,
                                receiver="AB"[h],
                                probe=pulse,
                                tick=t,
                                previous_signal=prev[32],
                                previous_charge=prev[33],
                                previous_weight=prev[35],
                                mix=prev[28] * prev[35]
                                + prev[36] * (64 - prev[35])
                                + 64 * prev[32],
                                signal_cost=prev[32] // 4,
                                charge_cost=prev[33] // 4,
                                energy_term=item["available"] // 8,
                                **item,
                            )
                        )
                prev = row
    return traces, early


def analyze(root, out, plan, controls):
    raw = lzma.decompress((root / "runs.xz").read_bytes())
    check(
        len(raw) == len(plan) * 2 * SPAN
        and digest(raw) == (root / "sha256.txt").read_text().strip(),
        "archive",
    )
    traces, early = audit(raw, plan, controls)
    outcomes, interactions, transfers = [], [], []
    for d, m in PAIRS:
        tests = {}
        for bit in (False, True):
            label = "bit" if bit else "signal"
            series = {
                (arm, h): response(
                    *(path[32::180] for path in traces[d, m, arm, h]), bit
                )
                for arm, h in product(ARMS, range(2))
            }
            for arm, h in product(ARMS, range(2)):
                own, donor = series["none", h], series["none", 1 - h]
                test = series[arm, h]
                key = dict(delay=d, mask=m, metric=label, arm=arm, receiver="AB"[h])
                row = dict(
                    **key,
                    full="donor"
                    if test == donor
                    else "receiver"
                    if test == own
                    else "other",
                    first_diff=next(
                        (
                            577 + i
                            for i, (v, w) in enumerate(zip(test, donor))
                            if v != w
                        ),
                        None,
                    ),
                )
                for t in (580, 592):
                    k = t - 577
                    x, y = traces[d, m, arm, h]
                    name = str(t)
                    row["free" + name] = x[k * 180 + 32]
                    row["probe" + name] = y[k * 180 + 32]
                    row["response" + name] = test[k]
                    row["donor" + name] = donor[k]
                    row["contrast" + name] = series[arm, 1][k] - series[arm, 0][k]
                    if (bit, t) in ((False, 580), (True, 592)):
                        check(own[k] != donor[k], "distinct")
                        tests[arm, h, t] = test[k] == donor[k]
                outcomes.append(row)
                if arm in ("QL", "QR", "LR", "QLR"):
                    effect = {}
                    for part in ARMS[:8]:
                        if part == "none" or set(part) <= set(arm):
                            size = 0 if part == "none" else len(part)
                            effect[part] = (-1) ** (len(arm) - size)
                    interactions.append(
                        dict(
                            **key,
                            **{
                                f"at{t}": sum(
                                    sign * series[p, h][t - 577]
                                    for p, sign in effect.items()
                                )
                                for t in (580, 592)
                            },
                        )
                    )
                tests[arm, h, label] = test == donor
        for criterion in (580, 592, "joint", "signal", "bit"):
            successes = []
            for arm in ARMS:
                ticks = (580, 592) if criterion == "joint" else (criterion,)
                a, b = [all(tests[arm, h, t] for t in ticks) for h in range(2)]
                both = a and b
                minimal = (
                    both
                    and arm != "all"
                    and not any(set(s) < set(arm) for s in successes)
                )
                if both:
                    successes.append(arm)
                transfers.append(
                    dict(
                        delay=d,
                        mask=m,
                        criterion=criterion,
                        arm=arm,
                        B_to_A=int(a),
                        A_to_B=int(b),
                        both=int(both),
                        minimal=int(minimal),
                    )
                )
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in [
        ("early", early),
        ("outcomes", outcomes),
        ("interactions", interactions),
        ("transfers", transfers),
    ]:
        save(out, name + ".csv", rows)


if __name__ == "__main__":
    plan, controls = design()
    path = Path(sys.argv[1])
    if len(sys.argv) == 2:
        out = collect(path, plan)
        analyze(out, out, plan, controls)
    else:
        analyze(path, Path(sys.argv[2]), plan, controls)
