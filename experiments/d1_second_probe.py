"""Exploratory D1: four-way response to identical second intervention."""
import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess

from d1_cycles import load, PIN, SEEDS
from d1_ecologie import check, extract, mask, sites, verify_tape, projection, IND

def digest(data):
    return hashlib.sha256(data).hexdigest()

def write_csv(path, rows):
    with path.open("w", newline="") as f:
        w=csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("trace", type=Path)
    p.add_argument("out", type=Path)
    a=p.parse_args()
    check(digest(a.trace.read_bytes().replace(b"\r\n",b"\n"))==PIN,"pinned trace")
    g=load(a.trace)
    a.out.mkdir(parents=True)
    src=Path("platforms/gbc/p10_main.c").read_text(encoding="utf-8")
    check(digest(src.encode())=="fd0a59b37c8de735ffe9a1062566af8dc0f7170d4adf1caa0dd75649dbbfeeb2","pinned source")
    (a.out/"d1_firmware.h").write_text(extract(src),encoding="utf-8")
    exe=(a.out/("d1_cycles.exe" if os.name=="nt" else "d1_cycles")).resolve()
    subprocess.run(["gcc","-std=c99","-O2","-Wall","-Wextra","-pedantic","-Werror",
                    "-I",str(a.out),"experiments/d1_cycles.c","-o",str(exe)],check=True)
    rawhash=hashlib.sha256()
    def replay(seed,arm,site,start):
        inp=f"{seed} 48 {arm} {site} {start.hex()}\n".encode()
        raw=subprocess.check_output([str(exe)],input=inp)
        check(raw==subprocess.check_output([str(exe)],input=inp),"double native replay")
        raw=raw.replace(b"\r\n",b"\n")
        rawhash.update(inp);rawhash.update(raw)
        phases={h:[] for h in "LP"}
        for r in csv.DictReader(io.StringIO(raw.decode())):
            check((r["seed"],r["duration"],r["arm"])==(str(seed),"48",arm),"identity")
            rs=phases[r["phase"]];k=int(r["k"])
            check(k==len(rs),"index")
            rec=(bytes.fromhex(r["state"]),bytes.fromhex(r["input"]),bytes.fromhex(r["uptake"]),int(r["regen"]),int(r["site"]),k)
            check(rec[3]==6 and rec[4]==(site if k==1 and r["phase"]=="P" else -1),"schedule")
            rs.append(rec)
        states={h:verify_tape(rs,(seed,arm,h)) for h,rs in phases.items()}
        for s in states.values():
            check(len(s)==257 and s[0]==start,"full restore")
            check(all(mask(x)==mask(start) for x in s[:65]),"no death during observation")
        return states
    rows=[]; fixture=[]
    for seed in SEEDS:
        for arm in "FM":
            site=g[seed,arm,"P"][1][4]
            starts={h:g[seed,arm,h][-1][0] for h in "LP"}
            prev_free={}
            for wait in (256,257):
                for i in ("L","P"):
                    check(mask(starts[i])==mask(starts["L"]) and starts[i][140:]==starts["L"][140:],"matched viability/clock/RNG")
                targets=sites(mask(starts["L"])) if seed==0xD07E0003 and arm=="F" and wait==256 else [site]
                for target in targets:
                    traces={h:replay(seed,arm,target,starts[h]) for h in "LP"}
                    A,B,C,D=(traces[h][t][:65] for h,t in (("L","L"),("P","L"),("L","P"),("P","P")))
                    check(all(a[140:]==b[140:]==c[140:]==d[140:] for a,b,c,d in zip(A,B,C,D)),"four-way clock/RNG")
                    if wait==257:
                        check(A==prev_free["L"][1:66] and B==prev_free["P"][1:66],"phase overlap")
                    else:
                        if target==site: prev_free={h:traces[h]["L"] for h in "LP"}
                    baseline=[k for k in range(65) if projection(A[k])!=projection(B[k])]
                    pulsed=[k for k in range(65) if projection(C[k])!=projection(D[k])]
                    response=[sum(abs((c[i]-a[i])-(d[i]-b[i])) for i in IND["x"]) for a,b,c,d in zip(A,B,C,D)]
                    rows.append(dict(seed=f"0x{seed:08X}",arm=arm,wait=wait,first_site=site,second_site=target,
                                     baseline_diff_ticks=len(baseline),second_diff_ticks=len(pulsed),
                                     first_second_diff=next(iter(pulsed),""),peak_response_contrast8=max(response[1:9]),
                                     response_contrast64=max(response[1:]),mask=f"0x{mask(A[0]):04X}"))
                    if seed==0xD07E0003 and arm=="F" and target==site:
                        for k in range(65):
                            aa,bb,cc,dd=A[k],B[k],C[k],D[k]
                            fixture.append(dict(wait=wait,k=k,site=site,
                                free_no_prior_signal=aa[4*site],free_prior_signal=bb[4*site],
                                second_no_prior_signal=cc[4*site],second_prior_signal=dd[4*site],
                                second_no_prior_tile=projection(cc)[0][site],second_prior_tile=projection(dd)[0][site],
                                free_projection_equal=int(projection(aa)==projection(bb)),
                                second_projection_equal=int(projection(cc)==projection(dd)),
                                response_contrast_l1=response[k],
                                free_no_prior_payload=aa.hex() if k in (0,4,18,19) else "",
                                free_prior_payload=bb.hex() if k in (0,4,18,19) else "",
                                second_no_prior_payload=cc.hex() if k in (0,4,18,19) else "",
                                second_prior_payload=dd.hex() if k in (0,4,18,19) else ""))
                if wait==256:
                    starts={h:prev_free[h][1] for h in "LP"}
    write_csv(a.out/"summary.csv",rows)
    write_csv(a.out/"fixture_seed3.csv",fixture)
    meta=dict(source_sha256=digest(src.encode()),original_trace_sha256=PIN,ordered_input_and_trace_sha256=rawhash.hexdigest(),
              compiler=subprocess.check_output(["gcc","--version"],text=True).splitlines()[0],
              python=__import__("sys").version.split()[0],native_double_run=True,emulator_parity=False,
              summary_sha256=digest((a.out/"summary.csv").read_bytes()),
              fixture_sha256=digest((a.out/"fixture_seed3.csv").read_bytes()))
    (a.out/"parity.json").write_text(json.dumps(meta,indent=2)+"\n")
    print(json.dumps(meta,indent=2))
if __name__=="__main__":
    main()
