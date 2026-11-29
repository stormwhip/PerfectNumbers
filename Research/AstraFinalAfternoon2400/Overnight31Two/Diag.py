import sys, subprocess
from pathlib import Path
HERE=Path("Research/AstraFinalAfternoon2400/Overnight31Two")
R=Path("Research")
sys.path[:0]=[str(R/"AstraFinalAfternoon2400/ThirtyOne"),str(R/"Session20261126")]
from Replay import B, BANNED, valuation
from PivotCheck import C
import sympy
p=subprocess.Popen(["wsl","-e","/mnt/e/PerfectNumbers/Research/AstraFinalAfternoon2400/Overnight31Two/qbank","/home/storm/opn/"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,bufsize=0)
def q(key):
    p.stdin.write((key+"\n").encode()); p.stdin.flush()
    line=p.stdout.readline().decode().strip()
    if line.endswith("MISS"): return []
    return [int(x) for x in line.split("=>",1)[1].split()]
keys={int(x) for x in (HERE/"ecpp_keys.txt").read_text().split()}
s=C.State([(31,2),(331,282)])
roots=[3,1830611537]
for r in roots:
    print("ROOT",r,"v_D",valuation(s.D,r))
seen=set()
def rec(z,a,depth):
    if depth>10 or z in seen: return
    seen.add(z)
    f=a+(a%2)
    facs=q(f"{z} {f+1}")
    print(" "*depth,"node",z,"a",a,"f",f,"bank",[str(x) for x in facs])
    for zz in facs:
        if zz==z: continue
        ok = zz<2**64 and sympy.isprime(zz) or zz in keys
        bad = zz in (19,7,11) or zz in dict(s.rows) or s.D%zz==0
        if pow(z,f+1,zz)!=1: print(" "*depth,"  factor",zz,"pow fail"); continue
        if s.D%zz==0: print(" "*depth,"  factor",zz,"divides D"); continue
        if not ok: print(" "*depth,"  factor",zz,"NOT CERTIFIED digits",len(str(zz))); continue
        rec(zz,1,depth+2)
for r in roots:
    rec(r,valuation(s.D,r),0)
p.stdin.close()
