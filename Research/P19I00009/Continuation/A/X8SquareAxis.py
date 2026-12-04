"""Certified extra x8 fixed-Euler square factors and compatible returns."""
import argparse,json,sys
from math import gcd,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import X8Further as F
from GroupedPrice import lower

QF=(3,186698929510282817847931,41061622169962537540067578711)
CERT={186698929510282817847931:(1652056716310793893,),41061622169962537540067578711:(84195561242091589,),
      3250912517583602350984217491573:(2916564420509636929961,),
      2916564420509636929961:(3159489647,8582303),10767604016410373869291:(703881931,206527037),
      365801504739349729660799143:(60966917456558288276799857,),
      60966917456558288276799857:(8719524807860167087643,),8719524807860167087643:(4450989988199,)}
OCT=(4249384889077,116385679616622571,3250912517583602350984217491573)


def cert(p):
    if p not in CERT:return F.certify(p)
    fs=CERT[p];z=prod(fs)
    assert p>2 and (p-1)%z==0 and z*z>p and len(set(fs))==len(fs)
    assert all(cert(q) for q in fs)
    return all(any(pow(a,p-1,p)==1 and gcd(pow(a,(p-1)//q,p)-1,p)==1 for a in range(2,64)) for q in fs)


def price(B,st,c,bank):
    original=F.certify;old=F.T.cost;stats={}
    def grouped(rows,ts,hints=()):
        F.T.cost=old
        try:v,z=lower(F.T,rows,ts,hints)
        finally:F.T.cost=grouped
        stats.update(z)
        return None if v is None else (v,v,{})
    F.T.cost=grouped
    # Expose the augmented certified registry only to the price call. Restore
    # both globals even if a resource guard aborts this replay.
    def augmented(q):
        if q not in CERT:return original(q)
        fs=CERT[q];z=prod(fs)
        assert (q-1)%z==0 and z*z>q and all(augmented(w) for w in fs)
        return all(any(pow(b,q-1,q)==1 and gcd(pow(b,(q-1)//w,q)-1,q)==1 for b in range(2,64)) for w in fs)
    F.certify=augmented
    try:z=F.price(B,st,c,bank)
    finally:F.certify,F.T.cost=original,old
    return z|{'grouped':stats}


def run(k,j):
    sc,B,st,a,bank=F.branch(2,2);p=F.NEXT[2]
    _,st,a=next(v for v in F.split(B,st,a,p) if v[0]==k)
    g=F.OUT[p].get(k,());assert F.sigma(p,k)%prod(g)==0 and all(cert(q) for q in g);bank|=set(g)
    assert a.d%F.Q==0 and cert(F.Q)
    live=[];out={}
    for e,ch,c in F.split(B,st,a,F.Q):
        live.append(e)
        if j and e not in j:continue
        g=QF if e==2 else ();assert F.sigma(F.Q,e)%prod(g)==0 and all(cert(q) for q in g)
        out[str(e)]=price(B,ch,c,bank|set(g));print(k,e,out[str(e)],file=sys.stderr,flush=True)
    return dict(scope=sc+[p,k],owner=F.Q,live=live,results=out,open=[e for e in live if not out.get(str(e),{}).get('closed')])

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('k',type=int);ap.add_argument('j',type=int,nargs='*');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=run(a.k,a.j)
    if a.check:assert not a.j and z==json.loads(Path(__file__).with_name(f'X8SquareAxis{a.k}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
