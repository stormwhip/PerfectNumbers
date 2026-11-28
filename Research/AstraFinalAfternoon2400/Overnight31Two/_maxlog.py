import re, glob, os
from pathlib import Path
H=Path("Research/AstraFinalAfternoon2400/Overnight31Two/Logs")
best={}
for f in H.glob("*.log"):
    txt=f.read_text(errors="ignore")
    m=re.search(r"att\d+_(\d+)\.log$",f.name) or re.search(r"tgt\d+_(\d+)\.log$",f.name) or re.search(r"real_(\d+)_",f.name) or re.search(r"sweep_(\d+)\.log$",f.name) or re.search(r"v2_(\d+)\.log$",f.name) or re.search(r"att_(\d+)\.log$",f.name)
    if not m: continue
    h=int(m.group(1))
    for d in re.findall(r"bound10\s+(\d+)",txt)+re.findall(r"best10\s+(\d+)",txt)+re.findall(r"digits\s+(\d+)",txt):
        d=int(d)
        if h not in best or d>best[h][0]: best[h]=(d,f.name)
for h in sorted(best): print(h,best[h])
