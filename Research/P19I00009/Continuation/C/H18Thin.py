"""Exact conditional joint-role supports for three h18 residual leaves."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H18 import P,Q,R,BASE,FULL
from Axis import exact
from Multi import mixed
from DoubleSupport import support
from Scope import O,S,T,SIG,prod,prime,scope,factors,init

H=18
EXTRA={2:(3,1627),4:(5,41,181,431,1201,1451,11063411),6:(71,211,3011)}


def context(e):
    assert __debug__ and e in EXTRA
    assert all(prime(p) for p in (P,Q,*BASE,*FULL)) and prod(FULL)==SIG(Q,2)
    assert SIG(S,H)%P==0 and SIG(P,2)%(Q*prod(BASE))==0
    ex=((P,2),(Q,e))+(((R,2),) if e==2 else ())
    rows=scope(H)|dict(ex)
    out=prod(SIG(a,b) for a,b in rows.items())
    extra=EXTRA[e]; assert all(prime(q) and SIG(R if e==2 else Q,2 if e==2 else e)%q==0 for q in extra)
    peel=BASE+(FULL if e==2 else ())+extra
    known=set(factors(H))|set(peel)|set(O.primes(3000))
    z=support(rows,tuple(r for r in known if out%r==0),prime)
    return ex,rows,peel,z


def run(es):
    init(); a=[]
    for e in es:
        ex,rows,peel,z=context(e)
        r=exact(H,ex,peel,banned=z['absent_bases'])
        m=mixed(H,rows,peel,receivers=(T,S,R if e==2 else Q),banned=z['absent_bases']) if not r['closed'] else None
        key=[18,H,*[q for t in ex for q in t]]
        assert r['scope']==key and (m is None or m['scope']==key)
        a.append(dict(scope=key,support=z,two_target=r,three_target=m,closed=r['closed'] or m['closed']))
    return dict(fibers=a)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__); ap.add_argument('heights',type=int,nargs='*'); ap.add_argument('--check',action='store_true'); b=ap.parse_args()
    q=json.loads(json.dumps(run(b.heights or tuple(EXTRA))))
    if b.check:assert q['fibers']==[u for u in json.loads((HERE/'H18ThinReceipt.json').read_bytes())['fibers'] if u['scope'][5] in (b.heights or EXTRA)]
    print(json.dumps(q,indent=2))
