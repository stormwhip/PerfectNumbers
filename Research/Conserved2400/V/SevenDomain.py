"""Independent exact-domain enumerator for the (7,34) lanes; stdlib only.
Fixed primes supplied by the frozen primality receipts; no imported proof kernels.
"""
from math import prod,gcd
from collections import Counter
from pathlib import Path
import json

B=10**2400
T=77192844961
Q=369182413416614361459515514121
R=2127431041
PIV={1:2270377793,4:Q,6:2894007317630785053815399944343291,16:R,22:R,24:R}
J=Path(__file__).resolve().parents[2]/'JointFrontier2400/Agents/D'

def form(rows):
    assert len(dict(rows))==len(rows)
    x=prod(p**h for p,h in rows)
    sig=prod((p**(h+1)-1)//(p-1) for p,h in rows)
    sp=[(p,h) for p,h in rows if h%2]
    if len(sp)>1 or any(p%4!=1 or h%4!=1 for p,h in sp) or sig>2*x or sig%19==0:return
    oth=sig//(sig&-sig)
    for p,h in rows:
        for _ in range(h):
            if oth%p:break
            oth//=p
        if oth%p==0:return
    if x*oth<=B:return x,oth

def domain(rows,p):
    x,d=form(rows);assert d%p==0 and p not in dict(rows)
    e=0
    while d%p==0:e+=1;d//=p
    bound=x*d*p**e; keep=set()
    while bound<=B:
        if form(rows+[(p,e)]):keep.add(e)
        e+=1;bound*=p
    return keep,e

def main():
    prior={f:set() for f in PIV}
    for fn in ['SlimReceipt.txt','DeepFourReceipt.txt','DeepSixReceipt.txt']:
        for line in (J/fn).read_text('utf-8-sig').splitlines():
            zs=line.split()
            if zs[0]=='LEAF':
                f,k=map(int,zs[1:3]);assert k not in prior[f];prior[f].add(k)
    ret={}
    for f,p in PIV.items():
        ds,t=domain([(7,34),(T,f)],p);assert prior[f]<=ds
        ret[f]=dict(tail=t,pivot=p,direct=len(ds),remaining=sorted(ds-prior[f]))
    ds,t=domain([(7,34),(T,24)],Q);assert t==63 and len(ds)==20
    rows=list(map(json.loads,(J/'GridReceipt.jsonl').read_text('utf-8-sig').splitlines()));assert len(rows)==17 and {r['h'] for r in rows}==ds-{25,29,30}
    total=Counter();grid={}
    for r in rows:
        h=r['h'];ds,t=domain([(7,34),(T,24),(Q,h)],R)
        inh,ex,rem=(set(r[k]) for k in ('inherited','excluded','remain'))
        assert inh==ds&prior[24] and (ex|rem)==ds-inh and not ex&rem and r['tail']==t
        total.update(dict(direct=len(ds),inherited=len(inh),shallow=len(ex),deep=len(rem) if h in {21,22,24} else 0,remain=0 if h in {21,22,24} else len(rem)))
        grid[h]=dict(tail=t,remaining=sorted(rem if h not in {21,22,24} else set()))
    assert [total[k] for k in ('direct','inherited','shallow','deep','remain')]==[632,43,183,21,385]
    return dict(primary=ret,ordered_grid=grid,grid_counts=total)
if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    print(json.dumps(main(),indent=2))
