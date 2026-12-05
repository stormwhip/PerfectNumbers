"""Prove exact paid closures across the x8 primary sextic 3389 axis."""
import argparse,json,sys
from pathlib import Path
from math import gcd,prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X8PrimarySextic import run as parent,problem,split,sigma,Q,FIXED,T
from X4DeepCerts import cert as base_cert
from PriceMitm import small_rows
import X4GridPrice as G, X8Abundance as A

P={783200213760621064399452807893:(4881947643025770409,),98192767688164919392310998326224532548163319:(193752012058105251165095843,),193752012058105251165095843:(807646501873,106431698551)}
F={3:(13,19,193,241),5:(61,6911,312999551),9:(503911,36328393,82761697),13:(5669,517139533,783200213760621064399452807893),17:(103,8161,3669553,98192767688164919392310998326224532548163319),19:(35184352925149,),23:(260477209,),25:(101,19996451),27:(3889,3511953127),29:(59,112927,32883101),31:(2357,11471),37:(337367,19445773864427359),39:(13,50779595456071),41:(83,),43:(14621,22537105904539),47:(1787,),51:(2143,),53:(658897,89337967),57:(19,229),59:(1063,3171594257783711),61:(710055373,24373577638087)}


def cert(p):
    if p not in P:return base_cert(p)
    fs=P[p];f=prod(fs)
    assert (p-1)%f==0 and f*f>p and all(cert(q) for q in fs)
    return all(any(pow(w,p-1,p)==1 and gcd(pow(w,(p-1)//q,p)-1,p)==1 for w in range(2,64)) for q in fs)


def ls(B,s,t,p):
    assert cert(p) and t.d%p==0 and p not in dict(s.exact)
    for ch in G.V._split(s,t,p,B):
        a=G.V._arithmetic(ch)
        if not a.conflict and a.x*a.d<=B and a.sigma<=2*a.x:yield dict(ch.exact)[p],ch,a


def branches(selected):
    z=parent();h=z['scope'];ban=set(z['bans']);p,_,B,st,a=problem(8);_,st,c=next(v for v in split(B,st,a,p) if v[0]==6)
    assert h==[2,6,2,719850697,8,p,6] and z['owner']==Q
    b=set(FIXED[8])|{29,617,Q}|set(T.O.primes(3000));rows={e:(s,t) for e,s,t in split(B,st,c,Q)}
    for e in selected:
        s,t=rows[e];fs=tuple(q for d,g in F.items() if (e+1)%d==0 for q in g)
        assert sigma(Q,e)%prod(fs)==0 and all(cert(q) for q in fs)
        yield e,h+[Q,e],B,s,t,b|set(fs),ban


def run(selected):
    z=parent();live=z['open'];assert selected and len(set(selected))==len(selected) and set(selected)<=set(live)
    old,sm,cf,asp=G.branch,G.small_rows,G.cert,A.split
    G.small_rows,G.cert,A.split=small_rows,cert,ls;out=[]
    try:
        for e,*b in branches(selected):
            G.branch=lambda *_:b;x=G.run(0,0);assert x['scope']==b[0]
            out.append(dict(height=e,**x));print(e,x,flush=True,file=sys.stderr)
    finally:G.branch,G.small_rows,G.cert,A.split=old,sm,cf,asp
    done={r['height'] for r in out if r['closed']}
    return dict(scope=z['scope'],owner=Q,live=live,results=out,open=[e for e in live if e not in done],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('heights',nargs='+',type=int);p.add_argument('--check',type=Path);a=p.parse_args();z=run(a.heights)
    if a.check:assert z==json.loads(a.check.read_bytes())
    print(json.dumps(z,sort_keys=True))
