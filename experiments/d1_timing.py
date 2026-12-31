"""Exploratory post-hoc 48-tick cohort: equal-time cellular loss controls."""
import argparse
import csv
import hashlib
import json
import os
from collections import defaultdict
from pathlib import Path
import subprocess

from d1_cycles import load, PIN, SEEDS, cycle
from d1_ecologie import check, extract, mask, sites, verify_tape, l1, IND

def digest(data):
    return hashlib.sha256(data).hexdigest()

def read(path, hist_only=False):
    data=defaultdict(list)
    with path.open() as f:
        for r in csv.DictReader(f):
            if r["duration"]!="48" or (hist_only and (r["arm"] not in "NF" or r["phase"]!="H")):
                continue
            key=(int(r["seed"]),r["arm"],r["phase"])
            k=int(r["k"]);check(k==len(data[key]),"row order")
            data[key].append((bytes.fromhex(r["state"]),bytes.fromhex(r["input"]),bytes.fromhex(r["uptake"]),int(r["regen"]),int(r["site"]),k))
    return data

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace",type=Path);parser.add_argument("out",type=Path)
    a=parser.parse_args()
    check(digest(a.trace.read_bytes().replace(b"\r\n",b"\n"))==PIN,"pinned trace")
    orig=load(a.trace); history=read(a.trace,True);a.out.mkdir(parents=True)
    inputs=[]
    losses=[]
    for seed in SEEDS:
        f=verify_tape(history[seed,"F","H"],(seed,"F","H"))
        check(len(f)==433 and f[-1]==orig[seed,"F","L"][0][0],"cut")
        masks=[mask(x) for x in f]
        inputs.append(str(seed)+" "+" ".join(map(str,masks)))
        for k in range(1,len(f)):
            for site in sites(masks[k-1]&~masks[k]):
                losses.append(dict(seed=f"0x{seed:08X}",tick=k,site=site))
    tape=("\n".join(inputs)+"\n").encode()
    src=Path("platforms/gbc/p10_main.c").read_text(encoding="utf-8")
    check(digest(src.encode())=="fd0a59b37c8de735ffe9a1062566af8dc0f7170d4adf1caa0dd75649dbbfeeb2","pinned source")
    (a.out/"d1_firmware.h").write_text(extract(src),encoding="utf-8")
    exe=(a.out/("d1_timing.exe" if os.name=="nt" else "d1_timing")).resolve()
    flags=["-std=c99","-O2","-Wall","-Wextra","-pedantic","-Werror"]
    subprocess.run(["gcc",*flags,"-I",str(a.out),"experiments/d1_timing.c","-o",str(exe)],check=True)
    raw=subprocess.check_output([str(exe)],input=tape)
    check(raw==subprocess.check_output([str(exe)],input=tape),"double run")
    trace=a.out/"trace.csv";trace.write_bytes(raw.replace(b"\r\n",b"\n"))
    data=read(trace);check(len(data)==48,"all control traces")
    rows=[];fixture=[]
    for seed in SEEDS:
        N=[r[0] for r in history[seed,"N","H"]]; F=[r[0] for r in history[seed,"F","H"]]
        fl=[r[0] for r in orig[seed,"F","L"]];fp=[r[0] for r in orig[seed,"F","P"]]
        fc=cycle(fl)
        for arm in "RJ":
            h=verify_tape(data[seed,arm,"H"],(seed,arm,"H"))
            check(len(h)==433,"history length")
            check(h[:257]==N[:257],"matched preparation")
            check(all(x[140:]==y[140:] for x,y in zip(h,F)),"matched age and RNG")
            expected=[mask(x) for x in F] if arm=="J" else [65535]*304+[mask(F[-1])]*129
            check([mask(x) for x in h]==expected,"end-of-tick mask")
            check(all(r[3]==6 and r[4]==-1 for r in data[seed,arm,"H"]),"normal resource control")
            L=verify_tape(data[seed,arm,"L"],(seed,arm,"L"));P=verify_tape(data[seed,arm,"P"],(seed,arm,"P"))
            site=orig[seed,"F","P"][1][4]
            check(len(L)==len(P)==257 and L[0]==P[0]==h[-1],"restored state and span")
            check(all(x[140:]==y[140:]==z[140:] for x,y,z in zip(L,P,fl)),"matched fork RNG")
            check(all(mask(x)==mask(L[0]) for x in L+P),"no new death")
            for phase in "LP":
                check(all(r[3]==6 and r[4]==(site if phase=="P" and r[5]==1 else -1) for r in data[seed,arm,phase]),"probe schedule")
            lc=cycle(L)
            closest=lambda inds:min(l1(x,y,inds) for x in fc[2] for y in lc[2])
            rows.append(dict(seed=f"0x{seed:08X}",arm=arm,site=site,mask=f"0x{mask(h[-1]):04X}",
                 F_period=fc[1],control_period=lc[1],control_cycle_start=lc[0],
                 disjoint_cycle=int(not(fc[2]&lc[2])),closest_X=closest(IND["x"]),
                 closest_E=closest(IND["e"]),final_F_X=l1(fl[-1],fp[-1],IND["x"]),
                 final_control_X=l1(L[-1],P[-1],IND["x"]),
                 final_F_E=l1(fl[-1],fp[-1],IND["e"]),final_control_E=l1(L[-1],P[-1],IND["e"])))
            if seed==0xD07E0003:
                for i in sites(mask(h[-1])):
                    fixture.append(dict(arm=arm,site=i,F_X=fl[0][i*4],control_X=L[0][i*4],
                       F_E=fl[0][i*4+2],control_E=L[0][i*4+2]))
    for name,records in [("summary.csv",rows),("losses.csv",losses),("fixture_seed3.csv",fixture)]:
        with (a.out/name).open("w",newline="") as f:
            w=csv.DictWriter(f,list(records[0]),lineterminator="\n");w.writeheader();w.writerows(records)
    meta=dict(source_sha256=digest(src.encode()),original_trace_sha256=PIN,trace_sha256=digest(trace.read_bytes()),
              tape_sha256=digest(tape),compiler=subprocess.check_output(["gcc","--version"],text=True).splitlines()[0],
              python=__import__("sys").version.split()[0],native_double_run=True,emulator_parity=False,
              files={p.name:digest(p.read_bytes()) for p in (a.out/"summary.csv",a.out/"losses.csv",a.out/"fixture_seed3.csv")})
    (a.out/"parity.json").write_text(json.dumps(meta,indent=2)+"\n")
    print(json.dumps(meta,indent=2))
if __name__=="__main__":
    main()
