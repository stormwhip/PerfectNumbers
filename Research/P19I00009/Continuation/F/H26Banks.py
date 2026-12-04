"""Typed role-bank checks under universally certified h26 abundance support bans."""
import json,sys
from fractions import Fraction
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H26Abundance import setup,evaluate,I,P,V,E,R,seed
from H54Tight import cost,accepts
from Roles import T,S,screen,V as bank
from PrimeFilter import primes


def bans(rows,hs):
    lo,ns=evaluate(rows,hs)
    if lo>2:return dict(closed=True,why='abundance')
    b=tuple(p for p in primes(1000) if p>2 and p not in ns and p not in rows and lo*I(p,1 if p%4==1 and not any(e%2 for e in rows.values()) else 2)>2)
    return dict(closed=False,base=lo,names=ns,bans=b)


def run(e):
    roots,h=setup();assert e in roots['primary']['spectrum'];rows={**seed(26),P:e};X,o,D=E.state(rows)
    w=bans(rows,h);assert not w['closed'];ns=w['names'];b=w['bans'];ts=tuple(p for p in (T,S,P) if V(o,p)<rows[p]);print(json.dumps(dict(stage='bans',scope=[12,26,P,e],bans=b)),flush=True)
    a,f,c=bank.ratio,bank.fermat,bank.cost
    def ratio(p,k,tt,gg,rr,out):
        z=R.C.sigma(p,k)
        if p in b or any(z%q==0 for q in b):return None
        return a(p,k,tt,gg,rr,out)
    bank.ratio,bank.fermat,bank.cost=ratio,lambda p:p not in b and accepts(p),cost
    try:z=screen(rows,ts,ns,layer='first')
    finally:bank.ratio,bank.fermat,bank.cost=a,f,c
    return dict(scope=[12,26,P,e],bans=b,**z)

if __name__=='__main__':
    for e in map(int,sys.argv[1:]):print(json.dumps(run(e)),flush=True)
