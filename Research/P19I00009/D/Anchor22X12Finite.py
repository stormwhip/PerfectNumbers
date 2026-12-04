"""Bounded exact q scan on narrowed exterior windows; some windows stay open."""
from math import gcd,prod
from pathlib import Path
import argparse,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ExteriorH6 as V


def run(doc,limit):
    targets=(V.S,V.A,V.T); ts=prod(targets)
    X=19**30*V.T**2*V.S**6*V.A**22*47**12
    counts=[0,0,0,0]; rejected=[]; surviving=[]
    for ix,text_a,text_b in doc['windows']:
        a,b=int(text_a),int(text_b)
        if b-a>limit:continue
        M=prod(t**j for t,j in zip(targets,ix)); rr=[]
        for k in range(a,b+1,2):
            counts[0]+=1
            if gcd(k,ts)>1:continue
            q=2*M*k-1
            if any(q%p==0 and q!=p for p in (3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97)):continue
            counts[1]+=1
            if any(pow(p,q-1,q)!=1 for p in (2,3,5)):continue
            counts[2]+=1
            # Hypothetical primality and exterior placement: without even
            # charging D, a nonfixed ordinary exponent has e+1 < L.
            L=3
            while 3**(L-1)*X*q<=V.B:L+=2
            if q>L and all((q-1)%d for d in range(3,L,2)):continue
            rr.append(k)
        if rr:surviving.append([ix,rr]); counts[3]+=len(rr)
        else:rejected.append(ix)
    return dict(limit=limit, counts=counts, rejected=rejected, survived=surviving, remaining=doc['remaining']-len(rejected))

if __name__=='__main__':
    assert __debug__;sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser();p.add_argument('--limit',type=int,default=100_000);p.add_argument('--check',action='store_true');a=p.parse_args()
    assert 0<=a.limit<=1_000_000
    z=run(json.loads(Path(__file__).with_name('Anchor22X12EmitterTightReceipt.json').read_bytes()),a.limit)
    if a.check:assert z==json.loads(Path(__file__).with_name('Anchor22X12FiniteReceipt.json').read_bytes())
    print(json.dumps(z))
