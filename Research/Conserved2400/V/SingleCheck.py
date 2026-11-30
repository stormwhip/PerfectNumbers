"""Certify the 7:12 positive v3 subcube, independently including the infinite tail."""
from ForestCheck import lower,xs,H,Recheck,val
from fractions import Fraction as F
from FifthCheck import sig,prime
from SevenDomain import form,B
from math import prod
from functools import cache
import json,gzip
from pathlib import Path
Q=16148168401;assert sig(7,12)==Q and sig(Q,42)%173==0 and prime(Q) and prime(173)
small=[p for p in range(3,100000,2) if prime(p)];E=Path(__file__).resolve().parent.parent/'E';historical={2:{4},6:{14,20,26,32,34,44,46,48,54},10:set()}

def ratio(p,h):return F(sig(p,h),p**h)
def abundance(rows,keys,exact=True,margin=None):
    y=prod(sig(p,h) for p,h in rows);a=prod(ratio(p,h) for p,h in rows);m=F(1)
    for p in keys:
        u=max(1,val(y,p)) if exact else 1;h=u+u%2;v=ratio(p,h);a*=v
        if p%4==1:m=min(m,ratio(p,u+(1-u)%4)/v)
    return a*m*(margin or 1)>2

def strong(rows,j,extra=None):
    x,d=form(rows);known={p for p in small+xs if d%p==0 and p not in dict(rows)};extra=extra or {};known-=extra.keys();margin=prod(ratio(p,a) for p,a in extra.items());bad={19}|{p for p in small[:35] if p not in set(dict(rows))|set(extra)|known and abundance(rows,known|{p},False,margin)}
    assert all(prime(p) for p in known)
    if extra:assert {5,11,13}<=bad
    data=json.load(gzip.open(H/f'UnifiedEvening2400/B/Tail7-{j}.json.gz'));don={'owners':data['edges'],'roots':data['roots'],'head':data['head']};ck=cache(Recheck(data['ecpp'],{}).prime)
    return lower(rows,list(known|set(extra)),don=don,bad=bad,forced=extra,checker=ck)

def main():
    delta=0
    for j,lo,hi in [(2,2,828),(6,8,170),(10,2,698)]:
        rows=[(7,12),(Q,42),(173,j)];dom=set(range(lo,hi+1,2))-historical[j];closed=set()
        for h in dom:
            p=rows+[(3,h)];x,d=form(p);ks=[q for q in small if d%q==0];
            if abundance(p,ks):closed.add(h)
        n=len(closed)
        if j==10:
            w=strong(rows,j,{3:524});assert w>B;closed|={h for h in dom if h>=524};print('tail floor',len(str(w))-1)
        if j==6:
            ds={int(line.split()[2]) for line in (E/'SingleTree.txt').read_text('utf-8-sig').splitlines() if 'None' not in line};assert ds<=dom and not ds&closed
            for h in sorted(ds):assert strong(rows+[(3,h)],j)>B
            closed|=ds
        delta+=len(closed);print('j/direct/abundance/total/remaining',j,len(dom),n,len(closed),len(dom-closed),flush=True)
    assert delta==296
if __name__=='__main__':
    assert __debug__;main()
