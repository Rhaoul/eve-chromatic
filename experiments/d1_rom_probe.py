"""D1 seed-3 replay on unmodified PASS10 ROM, scratch SRAM only."""
import argparse
import binascii
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
from collections import defaultdict

from d1_cycles import load,PIN
from d1_ecologie import check,projection,verify_tape
from pyboy import PyBoy

SEED=0xD07E0003
def digest(b): return hashlib.sha256(b).hexdigest()

def ram(payload):
    block=b"EVE1"+bytes([2,148,0,0])+bytes([1,0,0,0])+payload
    block+=binascii.crc_hqx(block,65535).to_bytes(2,"little")
    return io.BytesIO(block+bytes(8192-len(block)))

def native(runner,site,start):
    raw=subprocess.check_output([str(runner)],input=f"{SEED} 48 F {site} {start.hex()}\n".encode())
    out=defaultdict(list)
    for r in csv.DictReader(io.StringIO(raw.decode())):
        out[r["phase"]].append((bytes.fromhex(r["state"]),bytes.fromhex(r["input"]),bytes.fromhex(r["uptake"]),int(r["regen"]),int(r["site"]),int(r["k"])))
    for phase,rows in out.items(): verify_tape(rows,phase)
    return out

def addresses(em):
    names=["_p10_organism","_p10_pool","_p10_pred","_p10_rng_endo","_p10_ready","_p10_view_diag",
           "Fp10_main$p10_input$0_0$0","_p10_render","_e2_step"]
    return {n:em.symbol_lookup(n)[1] for n in names}

def capture(em,ad):
    read=lambda n,k:bytes(em.memory[ad[n]:ad[n]+k])
    org=read("_p10_organism",68)
    return org[:64]+read("_p10_pool",16)+read("_p10_pred",59)+b"\x00"+org[64:]+read("_p10_rng_endo",4)

def restore(em,ad,payload):
    # SDCC layout is checked by matching capture to the serialized source payload.
    blocks={"_p10_organism":payload[:64]+payload[140:144],"_p10_pool":payload[64:80],
            "_p10_pred":payload[80:139],"_p10_rng_endo":payload[144:148]}
    for name,value in blocks.items():
        em.memory[ad[name]:ad[name]+len(value)]=list(value)
    check(capture(em,ad)==payload,"scratch restore")

def em_run(rom,sym,rows,site,pressed,button=False,press_at=None):
    start=rows[0][0]
    em=PyBoy(str(rom),ram_file=ram(start),symbols=str(sym),window="null",sound_emulated=True,log_level="ERROR")
    em.set_emulation_speed(0)
    ad=addresses(em); states=[]; images=[]; inputs=[]; frames=[]
    staged=0; stage_done=not button; released=not button; held=button
    n=len(rows)
    press_at=set((1,) if pressed else ()) if press_at is None else set(press_at)
    inpaddr=ad["Fp10_main$p10_input$0_0$0"]
    if button: em.button_press("right")
    def on_step(_):
        nonlocal staged
        if not stage_done:
            check(em.memory[inpaddr+staged]==128,"cursor staging input")
            staged+=1
            return
        k=len(states)
        if not button and pressed and k==1: em.memory[inpaddr+site]=128
        inputs.append(bytes(em.memory[inpaddr:inpaddr+16]))
    def on_render(_):
        nonlocal stage_done
        if not stage_done:
            if staged<site: return
            check(staged==site,"cursor staging count")
            restore(em,ad,start)
            stage_done=True
        if states: images.append(em.screen.ndarray.copy())
        states.append(capture(em,ad))
        frames.append(em.frame_count)
        check(em.memory[ad["_p10_view_diag"]]==0,"normal mode")
    em.hook_register(0,ad["_e2_step"],on_step,None)
    em.hook_register(0,ad["_p10_render"],on_render,None)
    try:
        for i in range(400+7*n):
            em.tick(1,render=True,sound=False)
            if button and stage_done and not released:
                check(len(states)==1 and not inputs,"stage must finish before next logical tick")
                em.button_release("right")
                em.tick(1,render=True,sound=False)
                check(len(states)==1 and not inputs,"release frame before gesture")
                released=True; held=False
            if button and released:
                desired=len(states) in press_at
                if desired and not held: em.button_press("right")
                if not desired and held: em.button_release("right")
                held=desired
            if len(states)>=n+1: break
        check(len(states)>=n+1 and len(images)>=n,"render count")
        for k,r in enumerate(rows):
            check(states[k]==r[0],f"ROM payload mismatch k={k}: "+str([(i,x,y) for i,(x,y) in enumerate(zip(states[k],r[0])) if x!=y][:8]))
            if k: check(inputs[k-1]==r[1],f"ROM input mismatch k={k}")
        check(all(frames[k]-frames[k-1]==6 for k in range(2,n+1)),"render spacing")
        return states[:n],images[:n],frames[:n]
    finally: em.stop(save=False)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("rom",type=Path);p.add_argument("sym",type=Path);p.add_argument("trace",type=Path)
    p.add_argument("runner",type=Path);p.add_argument("out",type=Path)
    a=p.parse_args();a.out.mkdir(parents=True)
    check(digest(a.trace.read_bytes().replace(b"\r\n",b"\n"))==PIN,"pinned trace")
    g=load(a.trace);starts={h:g[SEED,"F",h][-1][0] for h in "LP"}
    out=[]
    for site,button in ((5,False),(6,False),(6,True)):
        result={}
        for h in "LP":
            traces=native(a.runner.resolve(),site,starts[h])
            for t in "LP":
                result[h+t]=em_run(a.rom,a.sym,traces[t][:65],site,t=="P",button=button)
        A,B,C,D=(result[k] for k in ("LL","PL","LP","PP"))
        for k in range(65):
            sa,sb,sc,sd=(v[0][k] for v in (A,B,C,D))
            ia,ib,ic,id_=(v[1][k] for v in (A,B,C,D))
            out.append(dict(mode="right_staged" if button else "direct",site=site,k=k,free_projection_equal=int(projection(sa)==projection(sb)),
             second_projection_equal=int(projection(sc)==projection(sd)),
             free_pixel_diff=int((ia!=ib).any(axis=2).sum()),second_pixel_diff=int((ic!=id_).any(axis=2).sum()),
             signal_no_prior=sc[site*4],signal_prior=sd[site*4]))
        print(site,button,[r for r in out if r["site"]==site and r["mode"]==("right_staged" if button else "direct") and r["second_pixel_diff"]])
    # Two real RIGHT gestures separated by a 256-tick history; stage only before k=0.
    # The no-first-gesture comparator is staged at cursor 6, the prior-gesture arm
    # at cursor 5, so both will be at cursor 6 for the second probe.
    result={}
    for h in "LP":
        traces=native(a.runner.resolve(),6,starts[h])
        for t in "LP":
            rows=g[SEED,"F",h]+traces[t][1:65]
            press_at=({1} if h=="P" else set())|({257} if t=="P" else set())
            result[h+t]=em_run(a.rom,a.sym,rows,5 if h=="P" else 6,False,button=True,press_at=press_at)
    A,B,C,D=(result[k] for k in ("LL","PL","LP","PP"))
    for k in range(65):
        j=256+k
        sa,sb,sc,sd=(v[0][j] for v in (A,B,C,D))
        ia,ib,ic,id_=(v[1][j] for v in (A,B,C,D))
        out.append(dict(mode="right_sequence",site=6,k=k,free_projection_equal=int(projection(sa)==projection(sb)),
            second_projection_equal=int(projection(sc)==projection(sd)),
            free_pixel_diff=int((ia!=ib).any(axis=2).sum()),second_pixel_diff=int((ic!=id_).any(axis=2).sum()),
            signal_no_prior=sc[24],signal_prior=sd[24]))
        if k in (0,2,6,7):
            from PIL import Image
            Image.fromarray(ic).save(a.out/f"sequence_C_{k:02}.png")
            Image.fromarray(id_).save(a.out/f"sequence_D_{k:02}.png")
    print("sequence",[r for r in out if r["mode"]=="right_sequence" and r["second_pixel_diff"]])
    for mode,site,expected in (("direct",5,{4:6,18:6,19:6}),("direct",6,{2:6,6:12,7:6}),
                               ("right_staged",6,{2:6,6:12,7:6}),("right_sequence",6,{2:6,6:12,7:6})):
        selected=[r for r in out if r["mode"]==mode and r["site"]==site]
        check(len(selected)==65 and all(r["free_pixel_diff"]==0 for r in selected),"baseline framebuffer")
        check({r["k"]:r["second_pixel_diff"] for r in selected if r["second_pixel_diff"]}==expected,"pixel checkpoints")
    with (a.out/"rom_summary.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,list(out[0]),lineterminator="\n");w.writeheader();w.writerows(out)
    from importlib.metadata import version
    meta=dict(rom_sha256=digest(a.rom.read_bytes()),symbol_sha256=digest(a.sym.read_bytes()),
             original_trace_sha256=PIN,pyboy=version("pyboy"),python=__import__("sys").version.split()[0],
             payload_and_input_parity=True,framebuffer_check=True,physical_validation=False,sound_measured=False,
             summary_sha256=digest((a.out/"rom_summary.csv").read_bytes()),
             images={p.name:digest(p.read_bytes()) for p in sorted(a.out.glob("sequence_*.png"))})
    (a.out/"rom_parity.json").write_text(json.dumps(meta,indent=2)+"\n")
    print(json.dumps(meta,indent=2))
if __name__=="__main__":main()
