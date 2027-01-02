"""Exploratory paired signal-response fidelity, original eight seeds only."""
import argparse,csv,hashlib,json,os,subprocess
from collections import defaultdict
from pathlib import Path
from d1_ecologie import check,extract,mask,verify_tape,IND
from d1_cycles import PIN,SEEDS

def digest(b):return hashlib.sha256(b).hexdigest()
def parse(p,old=False):
    data=defaultdict(list)
    with p.open() as f:
        for r in csv.DictReader(f):
            if r["duration"] not in ("32","48"):continue
            if old and (r["arm"] not in "NF" or r["phase"] not in "HL"):continue
            key=(int(r["seed"]),int(r["duration"]),r["arm"],r["phase"],0 if old else int(r["wait"]))
            k=int(r["k"]);check(k==len(data[key]),"row order")
            data[key].append((bytes.fromhex(r["state"]),bytes.fromhex(r["input"]),bytes.fromhex(r["uptake"]),int(r["regen"]),int(r["site"]),k))
    return data

def audio(s):
    cells=[s[i:i+4] for i in range(0,64,4)]
    x,q,e,w=(sum(c[i] for c in cells)//16 for i in range(4))
    raw=tuple(c[0]>>4 for c in cells)
    shift=0 if e<32 else 2 if e<96 else 1
    wave=(tuple(v>>shift if shift else 0 for v in raw),x>>4,shift)
    pad=(max(0,min(15,5+int((w-32)/3))),e>>5)
    omega=s[138]
    duty=0 if not omega else 0x40 if omega<128 else 0x80
    sweep=0 if not omega else 0x10|(1+(omega>>6))
    motor=(cells[8][0]>>4,duty,sweep) if cells[8][0]>=84 else None
    noise=(min(8,q>>4),7-(max(c[1] for c in cells)>>5)) if q>=24 else None
    return wave,pad,motor,noise

def diff(a,b):return tuple(x-y for x,y in zip(a,b))
def norm(x):return sum(map(abs,x))
def dist(a,b):return norm(diff(a,b))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("trace",type=Path);p.add_argument("out",type=Path);a=p.parse_args()
    check(digest(a.trace.read_bytes().replace(b"\r\n",b"\n"))==PIN,"pinned trace")
    old=parse(a.trace,True);a.out.mkdir(parents=True)
    src=Path("platforms/gbc/p10_main.c").read_text(encoding="utf-8")
    check(digest(src.encode())=="fd0a59b37c8de735ffe9a1062566af8dc0f7170d4adf1caa0dd75649dbbfeeb2","pinned source")
    (a.out/"d1_firmware.h").write_text(extract(src),encoding="utf-8")
    exe=(a.out/("d1_response.exe" if os.name=="nt" else "d1_response")).resolve()
    subprocess.run(["gcc","-std=c99","-O2","-Wall","-Wextra","-pedantic","-Werror",
                    "-I",str(a.out),"experiments/d1_response.c","-o",str(exe)],check=True)
    raw=subprocess.check_output([str(exe)])
    check(raw==subprocess.check_output([str(exe)]),"double native replay")
    trace=a.out/"trace.csv";trace.write_bytes(raw.replace(b"\r\n",b"\n"))
    data=parse(trace);states={k:verify_tape(v,k) for k,v in data.items()}
    for key,v in old.items():
        seed,d,arm,phase,_=key
        history=states[seed,d,arm,"H",0]
        if phase=="H":check([x[0] for x in v]==history[:len(v)],"pinned preparation overlap")
        else:
            cut=256+d+128
            n=len(history)-cut
            check([x[0] for x in v[:n]]==history[cut:],"pinned free overlap")
    summary=[];vectors=[];audio_rows=[]
    for seed in SEEDS:
        for d in (32,48):
            release=256+d
            histories={arm:states[seed,d,arm,"H",0] for arm in "FNJ"}
            check(all(len(x)==release+273 for x in histories.values()),"history coverage")
            check(all(mask(x)==mask(y) for x,y in zip(histories["F"],histories["J"])),"loss times")
            check(all(x[140:]==y[140:]==z[140:] for x,y,z in zip(*histories.values())),"matched history RNG")
            stable={}
            for arm,hist in histories.items():
                ps=[audio(s) for s in hist[release:]]
                stable[arm]=max((k for k in range(1,len(ps)) if ps[k]!=ps[k-1]),default=0)
                # Constant through observation end only; if last change is too late,
                # no sustained period of at least 16 full ticks was observed.
                audio_rows.append(dict(seed=f"0x{seed:08X}",duration=d,arm=arm,
                    last_parameter_change=stable[arm],flat_tail_ticks=272-stable[arm],
                    stable16=int(272-stable[arm]>=16),release_mask=f"0x{mask(hist[release]):04X}",
                    final_mask=f"0x{mask(hist[-1]):04X}"))
            for wait in range(0,257,32):
                cache={}
                def response(arm,age,site):
                    key=(arm,age,site)
                    if key in cache:return cache[key]
                    free=states[seed,d,arm,"L",age]
                    check(free[0]==histories[arm][release+age],"restored snapshot")
                    check(len(free)==17,"free span")
                    pkey=(seed,d,arm,str(site),age)
                    if pkey not in states:
                        check(not (mask(free[0])&(1<<site)),"only absent site can be skipped")
                        cache[key]=None;return None
                    pulse=states[pkey];check(len(pulse)==17 and pulse[0]==free[0],"paired restore")
                    check(all(x[140:]==y[140:] for x,y in zip(free,pulse)),"matched probe RNG")
                    check(all(r[3]==6 and r[4]==(site if r[5]==1 else -1) for r in data[pkey]),"single input")
                    check(all(r[3]==6 and r[4]==-1 for r in data[seed,d,arm,"L",age]),"free schedule")
                    v=tuple(pulse[k][i]-free[k][i] for k in range(2,17) for i in IND["x"])
                    deaths=any(mask(x)!=mask(y) for x,y in zip(free,pulse))
                    cache[key]=(v,deaths);return cache[key]
                for pair in ((5,6),(6,7)):
                    vals={arm:[response(arm,wait,site) for site in pair] for arm in "FNJ"}
                    normal_shift=[response("N",wait+1,site) for site in pair]
                    row=dict(seed=f"0x{seed:08X}",duration=d,wait=wait,pair=f"{pair[0]}/{pair[1]}",
                             F_mask=f"0x{mask(histories['F'][release+wait]):04X}",N_mask=f"0x{mask(histories['N'][release+wait]):04X}",
                             J_mask=f"0x{mask(histories['J'][release+wait]):04X}")
                    for arm,rs in vals.items():
                        eligible=all(r is not None for r in rs)
                        row[f"{arm}_eligible"]=int(eligible)
                        base=states[seed,d,arm,"L",wait]
                        row[f"{arm}_free_new_deaths"]=(mask(base[0])&~mask(base[-1])).bit_count()
                        row[f"{arm}_loss_mismatch"]=int(any(r[1] for r in rs if r is not None))
                        row[f"{arm}_separation"]=dist(rs[0][0],rs[1][0]) if eligible else ""
                    n=vals["N"];row["N_norm"]=sum(norm(r[0]) for r in n)
                    row["N_age_shift_error"]=sum(dist(x[0],y[0]) for x,y in zip(n,normal_shift))
                    for arm in "FJ":
                        rs=vals[arm]
                        row[f"{arm}_N_error"]=sum(dist(x[0],y[0]) for x,y in zip(rs,n)) if all(x is not None for x in rs) else ""
                    row["F_J_error"]=sum(dist(x[0],y[0]) for x,y in zip(vals["F"],vals["J"])) if all(x is not None for x in vals["F"]+vals["J"]) else ""
                    summary.append(row)
                    if pair==(5,6) and (seed,d) in ((0xD07E0006,32),(0xD07E0003,48)):
                        for arm,rs in vals.items():
                            for site,r in zip(pair,rs):
                                if r is None:continue
                                for k in range(2,17):
                                    v=r[0][16*(k-2):16*(k-1)]
                                    vectors.append(dict(seed=row["seed"],duration=d,wait=wait,arm=arm,site=site,k=k,
                                                        **{f"dx{i}":x for i,x in enumerate(v)}))
    for name,rows in (("summary.csv",summary),("audio_tail.csv",audio_rows),("fixture_vectors.csv",vectors)):
        with (a.out/name).open("w",newline="") as f:
            w=csv.DictWriter(f,list(rows[0]),lineterminator="\n");w.writeheader();w.writerows(rows)
    meta=dict(original_trace_sha256=PIN,source_sha256=digest(src.encode()),trace_sha256=digest(trace.read_bytes()),
              native_double_run=True,emulator_parity=False,compiler=subprocess.check_output(["gcc","--version"],text=True).splitlines()[0],
              python=__import__("sys").version.split()[0],files={name:digest((a.out/name).read_bytes()) for name in
                  ("summary.csv","audio_tail.csv","fixture_vectors.csv")})
    (a.out/"parity.json").write_text(json.dumps(meta,indent=2)+"\n")
    print(json.dumps(meta,indent=2))
if __name__=="__main__":main()
