"""D1 host-only seed pilot. Uses exact source functions; no ROM/emulator claim."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
from collections import defaultdict

def check(ok, message):
    if not ok:
        raise ValueError(message)

def extract(src):
    x=src[:src.index("static void on_vblank(")]
    for line in ["#include <gb/gb.h>", "#include <gb/cgb.h>", '#include "storage.h"',
                 "EveStorageMeta p10_meta;", "static uint8_t p10_payload[EVE_STORAGE_PAYLOAD_LEN];",
                 "static uint8_t p10_wave_cache[P10_CELLS];","static uint8_t p10_wave_valid;",
                 "static uint8_t p10_ch2_idx;","static uint8_t p10_ch2_vol;"]:
        check(x.count(line+"\n")==1, line)
        x=x.replace(line+"\n","")
    a=x.index("void p10_load_state("); b=x.index("void e2_step(",a)
    return x[:a]+x[b:]

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def mask(s):
    return sum((bool(s[4*i] or s[4*i+2])) << i for i in range(16))

def sites(m):
    return [i for i in range(16) if m>>i&1]

def components(m):
    if m==65535: return [16]
    out=[]
    for i in range(16):
        if m>>i&1 and not (m>>((i-1)%16)&1):
            n=1
            while m>>((i+n)%16)&1: n+=1
            out.append(n)
    return sorted(out)

def l1(a,b,idx):
    return sum(abs(a[i]-b[i]) for i in idx)

IND=dict(x=range(0,64,4),q=range(1,64,4),e=range(2,64,4),
         w=range(3,64,4),pool=range(64,80))
def motion(states):
    return {k:sum(l1(a,b,idx) for a,b in zip(states,states[1:]))
            for k,idx in IND.items()}

def projection(s):
    tile=tuple(1+(s[i]>>5) for i in IND["x"])
    edges=tuple(9+(s[i]-8)//6 for i in IND["w"])
    palette=tuple(4 if s[i+2]<48 else 1 if s[i+1]>=96 else 2 if s[i+2]>=128 else 0
                  for i in IND["x"])
    halo=0 if s[138]==0 else 1+(s[138]>>5)
    return tile, edges, palette, halo, int(s[32]>=84)

def rng_next(x):
    x ^= x<<13 & 0xFFFFFFFF
    x ^= x>>17
    x ^= x<<5 & 0xFFFFFFFF
    return x

def verify_tape(rows, key):
    state=[r[0] for r in rows]
    check(all(len(x)==148 for x in state), f"payload {key}")
    check(all(len(r[1])==16 and len(r[2])==16 for r in rows),f"input {key}")
    for (a,_,_,_,_,_), (b,u,up,regen,site,k) in zip(rows,rows[1:]):
        check(int.from_bytes(b[140:144],"little")==int.from_bytes(a[140:144],"little")+1,
              f"tick {key} {k}")
        expected=rng_next(int.from_bytes(a[144:148],"little"))
        check(int.from_bytes(b[144:148],"little")==expected,f"rng {key} {k}")
        v=bytearray(16)
        if expected>>24&1: v[8]=64+(a[138]>>2)
        if a[133]: v[0]=128
        if site>=0: v[site]=128
        check(v==u and b[133]==0,f"input latch {key} {k}")
        check(all(b[64+i]==min(64,a[64+i]-up[i]+regen) and 0<=up[i]<=a[64+i]
                  for i in range(16)),f"resource {key} {k}")
        check((mask(b)&~mask(a))==0,f"absorbing zero {key} {k}")
    return state

def analyze(path,out):
    groups=defaultdict(list)
    with path.open() as f:
        for r in csv.DictReader(f):
            key=(int(r["seed"]),int(r["duration"]),r["arm"],r["phase"])
            k=int(r["k"]); check(k==len(groups[key]),f"index {key}")
            groups[key].append((bytes.fromhex(r["state"]),bytes.fromhex(r["input"]),
                                bytes.fromhex(r["uptake"]),int(r["regen"]),int(r["site"]),k))
    data={key:verify_tape(rows,key) for key,rows in groups.items()}
    result=[]
    for seed in range(0xD07E0001,0xD07E0009):
        for d in (16,32,48,96):
            n=data[seed,d,"N","H"]; f=data[seed,d,"F","H"]
            cut=256+d+128
            check(len(n)==len(f)==cut+1 and n[:257]==f[:257],"matched prep")
            check(int.from_bytes(n[0][144:],"little")==seed,"direct initial RNG")
            check(all(a[140:]==b[140:] for a,b in zip(n,f)),"matched time and RNG")
            for arm,seq in (("N",n),("F",f)):
                h=groups[seed,d,arm,"H"]
                check(all(r[3]==(0 if arm=="F" and 256<r[5]<=256+d else 6)
                          and r[4]==-1 for r in h),"preparation inputs")
            m=bytearray(n[-1])
            for i in range(16):
                if not mask(f[-1])>>i&1: m[4*i]=m[4*i+2]=0
            common=mask(m)==mask(f[-1])
            site=next((i for i in sites(mask(m)) if i not in (0,8)),None) if common else None
            for arm,start in (("N",n[-1]),("F",f[-1]),("M",bytes(m))):
                L=data[seed,d,arm,"L"]; check(L[0]==start and len(L)==257,"free fork")
                check(all(r[3]==6 and r[4]==-1 for r in groups[seed,d,arm,"L"]),"free schedule")
                r={"seed":f"0x{seed:08X}","duration":d,"arm":arm,"release_mask":f"0x{mask((n if arm=='N' else f)[256+d]):04X}" if arm!="M" else "",
                   "cut_mask":f"0x{mask(start):04X}","cut_sites":" ".join(map(str,sites(mask(start)))),
                   "components":" ".join(map(str,components(mask(start)))),
                   "free_mask256":f"0x{mask(L[-1]):04X}",
                   "free_const80":int(all(x[:80]==start[:80] for x in L)),
                   "free_const_signal":int(all(l1(x,start,IND["x"])==0 for x in L)),
                   "free_const_projection":int(all(projection(x)==projection(start) for x in L)),
                   "free_motor_on":sum(x[32]>=84 for x in L[1:]),
                   "free_mean_signal":sum(sum(x[i] for i in IND["x"]) for x in L[1:])/(256*16),
                   "site":site if site is not None else "", "eligible":int(site is not None)}
                r.update({"free_motion_"+k:v for k,v in motion(L).items()})
                if site is not None:
                    P=data[seed,d,arm,"P"]; check(P[0]==start and len(P)==257,"pulse fork")
                    check(all(a[140:]==b[140:] for a,b in zip(L,P)),"fork rng")
                    check(all(t[3]==6 and t[4]==(site if t[5]==1 else -1)
                              for t in groups[seed,d,arm,"P"]),"pulse schedule")
                    dx=[l1(a,b,IND["x"]) for a,b in zip(L,P)]
                    de=[l1(a,b,IND["e"]) for a,b in zip(L,P)]
                    r.update(reactive=int(any(dx[1:9])),peak8=max(dx[1:9]),
                             first_signal=next((i for i,v in enumerate(dx) if v),None),
                             first_local=next((i for i,(a,b) in enumerate(zip(L,P)) if a[4*site]!=b[4*site]),None),
                             pulse_new_deaths=mask(start).bit_count()-mask(P[-1]).bit_count(),
                             free_new_deaths=mask(start).bit_count()-mask(L[-1]).bit_count(),
                             pulse_mask256=f"0x{mask(P[-1]):04X}",
                             return_exact=int(bool(any(dx[1:9])) and not any(dx[-32:]) and not any(de[-32:])),
                             return_full=int(all(a==b for a,b in zip(L[-32:],P[-32:]))))
                    for t in (32,128,256):
                        for k,idx in IND.items(): r[f"residual_{k}{t}"]=l1(L[t],P[t],idx)
                else:
                    check((seed,d,arm,"P") not in data,"ineligible pulse")
                result.append(r)
    keys=list(dict.fromkeys(k for r in result for k in r))
    with (out/"summary.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,keys,lineterminator="\n"); w.writeheader(); w.writerows(result)
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out",type=Path)
    parser.add_argument("--source",type=Path,default=Path("platforms/gbc/p10_main.c"))
    parser.add_argument("--runner",type=Path,default=Path("experiments/d1_ecologie.c"))
    args=parser.parse_args()
    args.out.mkdir(parents=True)
    src=args.source.read_text(encoding="utf-8")
    check(hashlib.sha256(src.encode()).hexdigest()=="fd0a59b37c8de735ffe9a1062566af8dc0f7170d4adf1caa0dd75649dbbfeeb2","PASS 10 source fingerprint (LF)")
    (args.out/"d1_firmware.h").write_text(extract(src),encoding="utf-8")
    exe=(args.out/("d1_runner.exe" if os.name=="nt" else "d1_runner")).resolve()
    flags=["-std=c99","-O2","-Wall","-Wextra","-pedantic","-Werror"]
    subprocess.run(["gcc",*flags,"-I",str(args.out),str(args.runner),"-o",str(exe)],check=True)
    paths=[args.out/name for name in ("run1.csv","run2.csv")]
    for p in paths:
        with p.open("wb") as file: subprocess.run([str(exe)],stdout=file,check=True)
    check(paths[0].read_bytes()==paths[1].read_bytes(),"double run")
    analyze(paths[0],args.out)
    meta={"source_sha256":hashlib.sha256(src.encode()).hexdigest(),
          "runner_sha256":digest(args.runner),"trace_sha256":digest(paths[0]),
          "summary_sha256":digest(args.out/"summary.csv"),
          "compiler":subprocess.check_output(["gcc","--version"],text=True).splitlines()[0],
          "flags":flags,"seed_convention":"direct 32-bit initial RNG state",
          "python":__import__("sys").version.split()[0],"emulator_parity":False}
    (args.out/"parity.json").write_text(json.dumps(meta,indent=2)+"\n")
    print(json.dumps(meta,indent=2))
if __name__=="__main__":
    main()
