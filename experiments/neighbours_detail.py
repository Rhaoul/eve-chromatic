"""Post hoc audit, R12 seed 733001 d=9. Instrument only a temporary host copy."""

import csv
import gzip
import subprocess
import sys
from pathlib import Path

root = Path(sys.argv[1])
src = Path("experiments/neighbours.c").read_text(encoding="utf8")
start = src.index("int main(")
src = (
    src[:start]
    + r"""
int main(void) {
    prepare(733001,'R',12);
    trial('N',0,0);
    trial('N',9,1);
    trial('J',9,1);
    trial('U',9,1);
    trial('V',9,1);
    return 0;
}
"""
)
src = src.replace(
    "static int trial(", "static uint8_t actual_l, actual_r;\nstatic int trial("
)
src = src.replace(
    "override_reads = arm != 'N';",
    """
        if (arm == 'N' && pulse && t == 17) {
            actual_l = incoming_l;
            actual_r = incoming_r;
        }
        if ((arm == 'U' && t == 17) || arm == 'V') {
            incoming_l = tape[t-1][60];
            incoming_r = tape[t-1][4];
        }
        if (arm == 'V' && t == 17) {
            incoming_l = actual_l;
            incoming_r = actual_r;
        }
        override_reads = arm != 'N';""",
)
hook = "step(pulse && t == d);"
if src.count(hook) != 1:
    raise ValueError("step site")
src = src.replace(
    hook,
    hook
    + r"""
        if (pulse && t >= 10 && t <= 25)
            fprintf(stderr,"%c,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",
                    arm,t,incoming_l,incoming_r,w,weighted,c->signal,c->charge,
                    c->energy,p10_pool[0],p10_uptake[0],c->signal >> 4);
""",
)
tmp = root / "detail.c"
tmp.write_text(src, encoding="utf8")
exe = root / "detail.exe"
subprocess.run(
    [
        "gcc",
        "-std=c99",
        "-Wall",
        "-Wextra",
        "-Werror",
        "-pedantic",
        "-O2",
        tmp,
        "-o",
        exe,
    ],
    check=True,
)
res = subprocess.run([exe], check=True, capture_output=True, text=True)
with (root / "swap.csv").open("w", newline="") as out:
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["arm", "death", "final_x", "final_e"])
    for arm, line in zip("NJUV", res.stdout.splitlines(), strict=True):
        writer.writerow([arm, *line.split(",")[-3:]])
header = "arm,t,left,right,w,weighted,x,q,e,pool,uptake,cost\n"
rows = list(csv.DictReader((header + res.stderr).splitlines()))
with gzip.open(root / "runs.csv.gz", "rt") as f:
    control = {
        r["arm"]: r
        for r in csv.DictReader(f)
        if r["seed"] == "733001" and r["h"] == "R" and r["d"] == "9"
    }
for arm in "NJ":
    band = [r for r in rows if r["arm"] == arm]
    if [int(r["t"]) for r in band] != list(range(10, 26)):
        raise ValueError("ticks")
    for field, key in [
        ("weighted", "sum16"),
        ("uptake", "uptake16"),
        ("cost", "cost16"),
    ]:
        if sum(int(r[field]) for r in band) != int(control[arm][key]):
            raise ValueError(key)
    if band[-1]["e"] != control[arm]["e16"]:
        raise ValueError("energy")
(root / "detail.csv").write_text(header + res.stderr, encoding="utf8")
