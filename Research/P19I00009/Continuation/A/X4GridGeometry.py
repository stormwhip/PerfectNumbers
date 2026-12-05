"""Scoped x4 square paired-grid geometric and lifted CRT endpoints."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4GridPrice import branch,cert,T,sigma,discount_gate
from X4Parity import blocks
from D2 import geometry
from Carrier import scan

PAIRS={(12,2),(16,2),(2,10)}


def run(e,f,cap):
    assert (e,f) in PAIRS and 1<=cap<=40_000_000
    sc,B,st,c,bank,bans=branch(e,f);n={q:T.R.C.valuation(c.d,q) for q in bank if c.d%q==0};assert all(cert(q) for q in n)
    b=blocks(st,c,n);assert b
    rows=dict(st.exact);ts=tuple(r for r,k in st.exact if r>(B//c.x).bit_length()+1 and c.sigma%r**k)
    gate=discount_gate(B,rows,c,n)
    z,U=geometry(B,rows,c,ts,n,b,lambda q,k:gate(q,k) and q not in bans and all(sigma(q,k)%s for s in bans))
    ok=not(z['interior'] or z['counts']['named_placement'] or z['counts']['ordinary_placement'][0]);out=[]
    if ok:
        for i,(k,Z) in enumerate(b):
            if not z['merged'][i]:continue
            out.append(scan(ts,k,Z,U[i+1],z['merged'][i],1_000_001,128,cap,z['geometry_order_pairs'][i],False,True,True))
    return dict(scope=sc,counts=z['counts'],raw_floor=z['raw_floor'],nonlinear_floor=z['nonlin_floor'],ready=ok,scans=out,
                closed=ok and all(not(x['guarded'] or x['oversize'] or x['divisors']) for x in out))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('pair',nargs=2,type=int);ap.add_argument('--cap',type=int,default=36_000_000);ap.add_argument('--check',action='store_true');a=ap.parse_args();z=run(*a.pair,a.cap)
    if a.check:assert z==json.loads(Path(__file__).with_name('X4GridGeometry'+'x'.join(map(str,a.pair))+'Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
