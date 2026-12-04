"""Conditional mandatory owner spectra in the three open x4 square leaves."""
import argparse,json,sys
from math import isqrt,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4GridPrice import branch,cert,advance,V,T,classes,sigma
from X4Parity import blocks,minimum

AXES={(2,2):18178585279268203483247259427,(2,6):11997645044320567,(2,8):11997645044320567}
HINTS={11997645044320567:{4:(11,1031,367321)},18178585279268203483247259427:{2:(3,67,52543,855826270291)}}


def run(e,f):
    sc,B,st,c,b,ban=branch(e,f);p=AXES[e,f];assert cert(p) and c.d%p==0
    live=[];out={}
    for ch in V._split(st,c,p,B):
        k=dict(ch.exact)[p];a=V._arithmetic(ch)
        if a.conflict or a.x*a.d>B or a.sigma>2*a.x:continue
        live.append(k);bad=[q for q in sorted(ban) if a.sigma%q==0]
        if bad:out[str(k)]=dict(closed=True,banned_output=bad);continue
        H=HINTS[p].get(k,());assert sigma(p,k)%prod(H)==0 and all(cert(q) for q in H)
        N={q:T.R.C.valuation(a.d,q) for q in b|set(H) if a.d%q==0}
        # classes uses the stock owner verifier. Moving the two locally
        # certified larger owners into unbooked debt is a safe weakening.
        n={q:v for q,v in N.items() if q<2**64 or q not in (1899740815646171396461,18178585279268203483247259427)}
        z=blocks(ch,a,N);r=[1 if isqrt(Z)**2==Z else minimum(Z,d) for d,Z in z] if z is not None and n==N else []
        P=prod(r);exact_euler=next((q for q,j in ch.exact if j%2),None);v=[]
        for eu,(_,J) in classes(B,ch,a,tuple(sorted(n)),ban).items():
            w=a.x*a.d*prod(q**(E[0]-n[q]) for q,E in J.items());w*=P//max(r,default=1) if eu is exact_euler is None else P
            v.append((eu,w))
        out[str(k)]=dict(closed=all(w>B for _,w in v),floors=[[eu,len(str(w))-1] for eu,w in v])
    return dict(scope=sc,owner=p,live=live,results=out,open=[k for k in live if not out[str(k)]['closed']],new_original_exclusions=[])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('pair',nargs=2,type=int);p.add_argument('--check',action='store_true');a=p.parse_args();z=run(*a.pair)
    if a.check:assert z==json.loads(Path(__file__).with_name(f'X4DeepOwners{a.pair[0]}x{a.pair[1]}Receipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
