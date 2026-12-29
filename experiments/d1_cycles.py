"""D1 post-hoc 48-tick cohort: exact 80-byte cycles and phase-matched delayed probes."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import subprocess
from collections import defaultdict

from d1_ecologie import check, extract, mask, sites, verify_tape, projection, l1, IND

PIN="f5cb389498a228a0ca73f9f1af47006adf13e630de2799db67c32b7e23b415c6"
SEEDS=range(0xD07E0001,0xD07E0009)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def load(path):
    groups=defaultdict(list)
    with path.open() as f:
        for r in csv.DictReader(f):
            if r["duration"]!="48" or r["arm"] not in "FM" or r["phase"] not in "LP":
                continue
            key=(int(r["seed"]),r["arm"],r["phase"])
            k=int(r["k"])
            check(k==len(groups[key]),f"index {key}")
            groups[key].append((bytes.fromhex(r["state"]),bytes.fromhex(r["input"]),
                                bytes.fromhex(r["uptake"]),int(r["regen"]),int(r["site"]),k))
    check(len(groups)==32,"48-tick cohort")
    for key,rs in groups.items():
        check(len(rs)==257,"span")
        states=verify_tape(rs,key)
        site=rs[1][4] if key[2]=="P" else -1
        check(all((mask(s)&257)==0 for s in states),"dead ordinary input targets")
        for r in rs[1:]:
            k=r[5]
            check(r[3]==6 and r[4]==(site if k==1 else -1),"schedule")
            check(all(not x or i in (0,8) or (k==1 and i==site)
                      for i,x in enumerate(r[1])),"input restriction")
    return groups

def cycle(states):
    seen={}
    x=[s[:80] for s in states]
    # At k=0 the pulsed orbit has not received its one intervention.
    # Start search at k=1 for pulsed; caller passes the appropriate offset.
    for j,s in enumerate(x):
        if s in seen:
            i=seen[s]
            p=j-i
            check(all(v==x[i+(k-i)%p] for k,v in enumerate(x[i:],i)),"repeat extends")
            return i,p,frozenset(x[i:j])
        seen[s]=j
    raise ValueError("no repeat in window")

def summarize(groups,wait):
    states={key:[r[0] for r in rs] for key,rs in groups.items()}
    rows=[]
    for seed in SEEDS:
        f=states[seed,"F","L"]
        m=states[seed,"M","L"]
        check(mask(f[0])==mask(m[0]) and f[0][140:]==m[0][140:],"matched cut")
        cf,cm=cycle(f),cycle(m)
        for arm in "FM":
            L=states[seed,arm,"L"]; P=states[seed,arm,"P"]
            site=groups[seed,arm,"P"][1][4]
            check(site==next(i for i in sites(mask(L[0])) if i not in (0,8)),"site")
            check(L[0]==P[0] and all(x[140:]==y[140:] for x,y in zip(L,P)),"paired start/RNG")
            cl=cf if arm=="F" else cm
            cp=cycle(P[1:])
            rows.append(dict(seed=f"0x{seed:08X}",wait=wait,arm=arm,site=site,
                 free_start=cl[0],free_period=cl[1],pulse_start=cp[0]+1,pulse_period=cp[1],
                 same_cycle=int(cl[2]==cp[2]),disjoint_cycle=int(not (cl[2]&cp[2])),
                 FM_free_disjoint=int(not(cf[2]&cm[2])),
                 FM_x64=l1(f[64],m[64],IND["x"]),FM_e64=l1(f[64],m[64],IND["e"]),
                 late_projection_equal=int(all(projection(a)==projection(b) for a,b in zip(L[129:],P[129:]))),
                 final_x=l1(L[-1],P[-1],IND["x"]),final_e=l1(L[-1],P[-1],IND["e"])))
    return rows

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    check(hashlib.sha256(args.trace.read_bytes().replace(b"\r\n",b"\n")).hexdigest()==PIN,"original trace fingerprint (LF)")
    groups=load(args.trace)
    args.out.mkdir(parents=True)
    records=summarize(groups,0)
    src=Path("platforms/gbc/p10_main.c").read_text(encoding="utf-8")
    check(hashlib.sha256(src.encode()).hexdigest()=="fd0a59b37c8de735ffe9a1062566af8dc0f7170d4adf1caa0dd75649dbbfeeb2","source")
    (args.out/"d1_firmware.h").write_text(extract(src),encoding="utf-8")
    runner=(args.out/("d1_cycles.exe" if __import__("os").name=="nt" else "d1_cycles")).resolve()
    subprocess.run(["gcc","-std=c99","-O2","-Wall","-Wextra","-pedantic","-Werror",
                    "-I",str(args.out),"experiments/d1_cycles.c","-o",str(runner)],check=True)
    results={}
    delayed={}
    for wait in (64,65):
        jobs=[]
        for seed in SEEDS:
            for arm in "FM":
                s=groups[seed,arm,"L"][wait][0]
                site=groups[seed,arm,"P"][1][4]
                jobs.append(f"{seed} 48 {arm} {site} {s.hex()}")
        tape=("\n".join(jobs)+"\n").encode()
        raw=subprocess.check_output([str(runner)],input=tape)
        check(raw==subprocess.check_output([str(runner)],input=tape),"double delayed run")
        p=args.out/f"wait{wait}.csv"; p.write_bytes(raw.replace(b"\r\n",b"\n"))
        g=load(p)
        for seed in SEEDS:
            for arm in "FM":
                for phase in "LP":
                    check(g[seed,arm,phase][0][0]==groups[seed,arm,"L"][wait][0],"restored delayed state")
                # Check that free replay agrees with the original trace wherever it overlaps.
                check([r[0] for r in g[seed,arm,"L"][:257-wait]]
                      ==[r[0] for r in groups[seed,arm,"L"][wait:]],"free replay overlap")
        records+=summarize(g,wait)
        delayed[wait]=g
        results[f"wait{wait}_sha256"]=sha(p)
    def pulsed(g,seed,arm):
        return cycle([r[0] for r in g[seed,arm,"P"]][1:])[2]
    results["same_pulsed_cycle_wait64_vs65"]={arm:sum(pulsed(delayed[64],s,arm)==pulsed(delayed[65],s,arm) for s in SEEDS) for arm in "FM"}
    results["same_pulsed_cycle_cut_vs_wait64"]={arm:sum(pulsed(groups,s,arm)==pulsed(delayed[64],s,arm) for s in SEEDS) for arm in "FM"}
    with (args.out/"cycles.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,list(records[0]),lineterminator="\n"); w.writeheader(); w.writerows(records)
    results.update(original_trace_sha256=PIN,cycles_sha256=sha(args.out/"cycles.csv"),
                   compiler=subprocess.check_output(["gcc","--version"],text=True).splitlines()[0],
                   python=__import__("sys").version.split()[0],emulator_parity=False)
    (args.out/"parity.json").write_text(json.dumps(results,indent=2)+"\n")
    print(json.dumps(results,indent=2))

if __name__=="__main__":
    main()
