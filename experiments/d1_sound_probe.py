"""Measure existing PASS10 APU output on the synthetic D1 fixtures; no audio edits."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from collections import defaultdict
import wave
import numpy as np
from pyboy import PyBoy
from d1_rom_probe import SEED, ram, addresses, capture, restore, native
from d1_ecologie import check, verify_tape
from d1_timing import read
from d1_cycles import load,PIN

def digest(data): return hashlib.sha256(data).hexdigest()

def audio_params(s):
    cells=[s[i:i+4] for i in range(0,64,4)]
    x,q,e,w=(sum(c[i] for c in cells)//16 for i in range(4))
    table=tuple(c[0]>>4 for c in cells)
    level=0 if e<32 else 2 if e<96 else 1 # number of right shifts; zero code is mute
    effective=tuple(0 if not level else v>>level for v in table)
    return dict(raw=table,effective=effective,pitch=x>>4,level=level,
                pad_pitch=max(0,min(15,5+int((w-32)/3))),pad_volume=e>>5,
                motor=int(cells[8][0]>=84),noise_volume=min(8,q>>4) if q>=24 else 0)

def run(rom,sym,rows,cursor=None,press_at=()):
    em=PyBoy(str(rom),ram_file=ram(rows[0][0]),symbols=str(sym),window="null",
             sound_emulated=True,sound_sample_rate=48000,log_level="ERROR")
    em.set_emulation_speed(0)
    ad=addresses(em); states=[]; inputs=[]; events={}; framepcm={}
    stage_done=cursor is None; released=stage_done; held=not stage_done; staged=0
    inpaddr=ad["Fp10_main$p10_input$0_0$0"]
    lookup=lambda n:em.symbol_lookup(n)[1]
    audio_addr=lookup("_p10_audio_step")
    cache_addr=lookup("Fp10_main$p10_wave_cache$0_0$0")
    valid_addr=lookup("Fp10_main$p10_wave_valid$0_0$0")
    if held:em.button_press("right")
    def on_step(_):
        nonlocal staged
        if not stage_done:
            check(em.memory[inpaddr+staged]==128,"staging input")
            staged+=1
        else: inputs.append(bytes(em.memory[inpaddr:inpaddr+16]))
    def on_render(_):
        nonlocal stage_done
        if not stage_done:
            if staged<cursor:return
            check(staged==cursor,"staging count")
            restore(em,ad,rows[0][0])
            stage_done=True
        states.append(capture(em,ad))
    def on_audio(_):
        if not stage_done:return
        k=len(states)-1
        if k<0:return
        s=capture(em,ad)
        check(s==states[-1],"audio state matches render")
        params=audio_params(s)
        desired=bytes((v<<4)|v for v in params["raw"])
        changed=int(not em.memory[valid_addr] or bytes(em.memory[cache_addr:cache_addr+16])!=desired)
        check(k not in events,"one audio update")
        events[k]=(em.frame_count,params,changed)
    em.hook_register(0,ad["_e2_step"],on_step,None)
    em.hook_register(0,ad["_p10_render"],on_render,None)
    em.hook_register(0,audio_addr,on_audio,None)
    def frame():
        em.tick(1,render=True,sound=True)
        a=em.sound.ndarray.copy()
        check(a.dtype==np.int8 and a.ndim==2 and a.shape[1]==2,"PCM type")
        framepcm[em.frame_count-1]=a
    try:
        n=len(rows)
        for _ in range(400+7*n):
            frame()
            if cursor is not None and stage_done and not released:
                check(len(states)==1 and not inputs,"stage boundary")
                em.button_release("right");frame()
                check(len(states)==1 and not inputs,"release frame")
                released=True;held=False
            if cursor is not None and released:
                want=len(states) in press_at
                if want and not held:em.button_press("right")
                if not want and held:em.button_release("right")
                held=want
            if len(states)>=n+1:break
        check(len(states)>=n+1,"render coverage")
        for k,r in enumerate(rows):
            check(states[k]==r[0],f"payload parity {k}")
            if k:check(inputs[k-1]==r[1],f"input parity {k}")
        check(all(k in events for k in range(1,n)),"audio coverage")
        check(all(events[k+1][0]-events[k][0]==6 for k in range(1,n-1)),"audio cadence")
        # Full five frames after the update frame, strictly before the next update.
        windows={}
        for k in range(1,n):
            f=events[k][0]
            windows[k]=np.concatenate([framepcm[j] for j in range(f+1,f+6)])
            check(3900<=len(windows[k])<=4100,"five-frame sample count")
        return windows,events,framepcm
    finally:em.stop(save=False)

def rms(x):
    y=x.astype(np.float64);return float(np.sqrt(np.mean(y*y)))
def ac(x):
    y=x.astype(np.float64);return rms(y-y.mean(axis=0))
def spectrum(x):
    y=x[:3900].astype(np.float64); y-=y.mean(axis=0)
    v=np.abs(np.fft.rfft(y*np.hanning(len(y))[:,None],axis=0)).sum(axis=1)
    return v/max(v.sum(),1e-12)
def flux(a,b):return float(np.abs(spectrum(a)-spectrum(b)).sum())
def save_csv(path,rows):
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator="\n");w.writeheader();w.writerows(rows)

def write_wav(path,pcm):
    # Exact signed 8-bit to PCM16 mapping with one common gain (x256), no normalization.
    with wave.open(str(path),"wb") as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(48000)
        w.writeframes((pcm.astype(np.int16)*256).astype("<i2").tobytes())

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("rom","sym","trace","runner","timing_trace","out"):p.add_argument(name,type=Path)
    a=p.parse_args();a.out.mkdir(parents=True)
    check(digest(a.trace.read_bytes().replace(b"\r\n",b"\n"))==PIN,"pinned trace")
    check(digest(a.rom.read_bytes())=="78b284e24c5fb04a71bedaa443f464e2d41ee37decf6673869a8ca17772d0133","pinned ROM")
    g=load(a.trace); starts={h:g[SEED,"F",h][-1][0] for h in "LP"}
    normal=read(a.trace);timing=read(a.timing_trace)
    check(digest(a.timing_trace.read_bytes().replace(b"\r\n",b"\n"))=="ad2d13ee96b5d11ddeb9f97a8304634a3633d6004a3f0321e3251ef8c25c1ae6","pinned timing trace")
    params_rows=[]
    for seed in range(0xD07E0001,0xD07E0009):
        for arm in "NFJ":
            source=timing if arm=="J" else normal
            rows=source[seed,arm,"L"]
            states=verify_tape(rows,(seed,arm))
            ps=[audio_params(s) for s in states]
            params_rows.append(dict(seed=f"0x{seed:08X}",arm=arm,
                raw_tables=len({p["raw"] for p in ps[1:]}),
                effective_tables=len({p["effective"] for p in ps[1:]}),
                pitches=len({p["pitch"] for p in ps[1:]}),
                motor_triggers=sum(p["motor"] for p in ps[1:]),
                noise_triggers=sum(p["noise_volume"]>0 for p in ps[1:]),
                pad_pitch_at_cut=ps[0]["pad_pitch"],pad_volume_at_cut=ps[0]["pad_volume"],
                wave_shift_at_cut=ps[0]["level"],wave_pitch_at_cut=ps[0]["pitch"],
                raw_at_cut="".join(f"{v:x}" for v in ps[0]["raw"]),
                effective_at_cut="".join(f"{v:x}" for v in ps[0]["effective"])))
    save_csv(a.out/"parameters.csv",params_rows)
    result={}; hashes={}
    for h in "LP":
        traces=native(a.runner.resolve(),6,starts[h])
        for t in "LP":
            key=h+t
            rows=g[SEED,"F",h]+traces[t][1:65]
            schedule=({1} if h=="P" else set())|({257} if t=="P" else set())
            args=(a.rom,a.sym,rows,5 if h=="P" else 6,schedule)
            a1=run(*args);a2=run(*args)
            w,e,pcm=a1;w2,e2,pcm2=a2
            check(e==e2 and pcm.keys()==pcm2.keys() and all(np.array_equal(pcm[k],pcm2[k]) for k in pcm),"raw PCM double run")
            hashes[key]=digest(b"".join(v.tobytes() for v in pcm.values()))
            result[key]=(w,e,pcm)
            print("sequence",key,hashes[key],flush=True)
    metrics=[]
    A,B,C,D=(result[k] for k in ("LL","PL","LP","PP"))
    for j in range(65):
        k=256+j
        a1,b,c,d=(v[0][k] for v in (A,B,C,D))
        pa,pb,pc,pd=(v[1][k][1] for v in (A,B,C,D))
        length=min(map(len,(a1,b,c,d)));a1,b,c,d=(x[:length] for x in (a1,b,c,d))
        metrics.append(dict(k=j,samples=length,free_rms_A=rms(a1),free_rms_B=rms(b),
            second_rms_C=rms(c),second_rms_D=rms(d),free_ac_A=ac(a1),free_ac_B=ac(b),
            second_ac_C=ac(c),second_ac_D=ac(d),free_pcm_diff_rms=rms(a1.astype(float)-b),
            second_pcm_diff_rms=rms(c.astype(float)-d),free_spectrum_l1=flux(a1,b),
            second_spectrum_l1=flux(c,d),free_effective_equal=int(pa["effective"]==pb["effective"]),
            second_raw_equal=int(pc["raw"]==pd["raw"]),second_effective_equal=int(pc["effective"]==pd["effective"]),
            wave_retrigger_C=C[1][k][2],wave_retrigger_D=D[1][k][2]))
    save_csv(a.out/"sequence_metrics.csv",metrics)
    for name,res in (("A",A),("B",B),("C",C),("D",D)):
        # Contiguous full frames, from 8 logical ticks before the second gesture
        # through 32 ticks after; include transition frames in listening copy.
        start=res[1][248][0];end=res[1][288][0]
        write_wav(a.out/f"sequence_{name}.wav",np.concatenate([res[2][f] for f in range(start,end)]))
    rows=[]
    for arm in "NFJ":
        source=timing if arm=="J" else normal
        args=(a.rom,a.sym,source[SEED,arm,"L"][:129])
        w,e,pcm=run(*args)
        _,e2,pcm2=run(*args)
        check(e==e2 and pcm.keys()==pcm2.keys() and all(np.array_equal(pcm[k],pcm2[k]) for k in pcm),"raw rest PCM double run")
        # Drop first 16 ticks of audio start-up. Fixed 5-frame analysis windows.
        levels=[ac(w[k]) for k in range(17,129)]
        changes=[flux(w[k-1],w[k]) for k in range(18,129)]
        rows.append(dict(arm=arm,mean_ac_rms=float(np.mean(levels)),sd_ac_rms=float(np.std(levels)),
                         mean_spectral_flux=float(np.mean(changes)),median_spectral_flux=float(np.median(changes)),
                         PCM_sha256=digest(b"".join(x.tobytes() for x in pcm.values()))))
        first=e[17][0];last=e[57][0]
        write_wav(a.out/f"rest_{arm}.wav",np.concatenate([pcm[f] for f in range(first,last)]))
        print("rest",arm,rows[-1],flush=True)
    save_csv(a.out/"rest_metrics.csv",rows)
    meta=dict(rom_sha256=digest(a.rom.read_bytes()),trace_sha256=PIN,pyboy="2.9.0",sample_rate=48000,
              source_pcm="signed int8 stereo copied after each single frame",sequence_double_run=True,rest_double_run=True,
              sequence_hashes=hashes,files={p.name:digest(p.read_bytes()) for p in a.out.iterdir() if p.suffix in (".csv",".wav")})
    (a.out/"parity.json").write_text(json.dumps(meta,indent=2)+"\n")
if __name__=="__main__":main()
