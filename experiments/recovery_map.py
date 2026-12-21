"""Create a standalone, keyboard-accessible grid from the paired counts."""

import csv
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
with (root / "map.csv").open() as source:
    rows = list(csv.DictReader(source))
keys = ["saved", "harmed", "both_alive", "both_dead", "postponed"]
grid = {}
for r in rows:
    line = grid.setdefault(r["h"] + r["dose"], [])
    if int(r["delay"]) != len(line) + 1:
        raise ValueError("delay")
    line.append([int(r[k]) for k in keys])
if len(grid) != 16 or any(len(row) != 32 for row in grid.values()):
    raise ValueError("shape")
page = """<!doctype html><html lang="fr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>EVE · Fenêtres de récupération</title>
<style>
*{box-sizing:border-box}body{background:#101820;color:#eef6fa;margin:3vw auto;width:94%;max-width:1380px;font:16px/1.5 system-ui}
h1{font-size:clamp(24px,3vw,38px);line-height:1.15;margin:.3em 0}
p{max-width:85ch}small{color:#93dece;letter-spacing:.13em}
section{overflow:auto}table{width:100%;border-spacing:3px;white-space:nowrap}th{font-size:13px;font-weight:500;color:#b9c9d4}
th:first-child{position:sticky;left:0;background:#101820;padding-right:8px}td{padding:0}
button{border:none;border-radius:3px;color:white;width:100%;min-width:27px;height:29px;font:bold 12px monospace;cursor:pointer}
button:hover,button:focus,button.sel{outline:2px solid white;outline-offset:0}
tr:nth-child(4n+2)>*{padding-top:8px}
output{display:block;padding:14px;background:#1e3040;border-left:4px solid #6fddc1;margin:16px 0}
b{color:#87eed3}strong{color:#ffaf92}
</style>
<small>EVE CHROMATIC · PASS 10 · 64 GRAINES</small>
<h1>Quand une impulsion change la survie</h1>
<p>Chaque colonne donne le délai en ticks depuis le dernier bit du maintien. Un tick dure environ 100 ms. Le nombre indique combien de trajectoires sur 64 changent d’issue à 512 ticks.</p>
<p><b>+ Extinction évitée</b> &nbsp; <strong>− Extinction provoquée</strong> &nbsp; · Même issue que sans impulsion</p>
<section><table id="map"></table></section>
<output id="detail" aria-live="polite"></output>
<p>Choisis une case pour lire les quatre issues appariées. Un report reste classé comme extinction si la cellule s’éteint avant la fin du suivi.</p>
<p>C à froid · S après 256 ticks sans A · P après une stimulation récente · R après cette stimulation suivie de 32 ticks de repos supplémentaires. Le nombre à droite de la lettre donne la durée du maintien en ticks.</p>
<script>
const grid=DATA, table=document.querySelector('table'), out=document.querySelector('output');
function label(row,text){const th=document.createElement('th');th.textContent=text;row.append(th)}
let head=table.insertRow();label(head,'Délai →');for(let i=1;i<=32;i++)label(head,i);
let selected;
for(const [id,line] of Object.entries(grid)){
 const row=table.insertRow();label(row,id);
 line.forEach(([a,b,c,d,p],i)=>{
 const btn=document.createElement('button');row.insertCell().append(btn);
 btn.textContent=a?'+'+a:b?'−'+b:'·';
 btn.style.background=a?'#177465':b?'#99452e':'#253443';
 const desc=id+' · Délai '+(i+1)+' · Extinctions évitées '+a+' · Provoquées '+b+' · Survie commune '+c+' · Extinction commune '+d+' (dont '+p+' retardées)';
 btn.setAttribute('aria-label',desc);
 btn.onclick=btn.onfocus=()=>{if(selected)selected.classList.remove('sel');selected=btn;btn.classList.add('sel');out.textContent=desc};
 if(id==='P4'&&i===12)btn.click()
 })}
</script></html>
"""
(root / "map.html").write_text(
    page.replace("DATA", json.dumps(grid, separators=(",", ":"))), encoding="utf8"
)
