"""Read-only independent verifier of the V22 leaf/window accounting.
Uses the upstream V22 verifier for the tree and prior proven W, but no exports,
producer arithmetic, producer classifier, or producer prime tables as premises.
"""
import argparse, json, sys
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from math import gcd,isqrt,prod
from pathlib import Path

H=Path(__file__).resolve().parent
L=H.parents[1]/'Dec04Frontier2400'/'LowKeys'
sys.path[:0]=[str(L),str(H.parents[1]/'ProofTreeV22')]
import Verify
from BigPrime import load_registry
from Replay import verify_7_history,window58

P=4534166740403
sat=1657512883366138664291
limit=10**2400
base=419*sum(P**k for k in range(59)); remainder=base//(419*sat)
small=[]
for k in range(2,3001):
    if all(k%p for p in small if p*p<=k):small.append(k)

def strip(z,p):
    e=0
    while z%p==0:e+=1;z//=p
    return e,z

@lru_cache(maxsize=4096)
def core(rows):
    x=s=1
    for p,e in rows:
        x*=p**e;s*=(p*p**e-1)//(p-1)
    v,d=strip(s,2); conflict=(v>1)
    for p,e in rows:
        n,d=strip(d,p); conflict|=n>e
    return x,s,d,conflict

@lru_cache(maxsize=4096)
def operands(rows,pres):
    x,s,d,conflict=core(rows)
    r=gcd(remainder,d); other=d//r
    required=set(pres)
    for p in small+[sat]:
        if other%p==0:required.add(p)
    occupied={p for p,e in rows}; assert not occupied&required
    m=x*d;lo=hi=Fraction(s,x)
    for p in required:
        assert r%p and p<2*P**51-1
        n,other=strip(other,p); exponent=max(2,2*((n+1)//2))
        m*=p**(exponent-n)
        lo*=Fraction(p**(exponent+1)-1,(p-1)*p**exponent)
        hi*=Fraction(p,p-1)
    for block,lower in [(r,10**7),(other,3000)]:
        z=lower
        while z<=block:
            hi*=Fraction(lower,lower-1);z*=lower
    return m,lo,hi,occupied|required

def evidence(rows,pres,bans,i):
    x,s,d,conflict=core(rows);q=2*P**i-1
    if conflict or any(s%p==0 for p in bans):return {'conflict'}
    if d//gcd(d,base)>=q:return set()
    if x*d*q>limit:return {'size'}
    m,lo,hi,taken=operands(rows,pres)
    if m*q>limit:return {'parity-size'}
    if lo>=2:return {'abundant'}
    budget=isqrt(limit//(m*q));hi*=Fraction(q+1,q)
    for p in small:
        if p==2 or p in bans or p in taken:continue
        if budget<p:return {'road'} if hi<=2 else set()
        budget//=p;hi*=Fraction(p,p-1)
        if hi>=2:break
    return set()

def check(l,st,record):
    rows=tuple(st.exact); pres=frozenset(st.present); ban=frozenset(st.ban)
    assert [list(x) for x in rows]==l['exact'] and sorted(pres)==l['present'] and sorted(ban)==l['ban']
    x,s,d,conflict=core(rows);assert not conflict
    odd=[p for p,e in rows if e%2];q=2*P**51-1
    if odd:
        assert len(odd)==1 and odd[0]<q; initial='fixed-euler'
    else:
        assert d//gcd(d,base)<q
        initial='base-size' if x*d*q>limit else 'baseline-open'
    assert record['baseline']==initial and len(record['windows'])==7
    for i,reason in enumerate(record['windows'],51):
        if initial!='baseline-open':assert reason==initial;continue
        if reason=='open':continue # no proof obligation or false inference
        if reason!='split3':assert reason in evidence(rows,pres,ban,i);continue
        assert 3 in pres and 3 not in dict(rows)
        k,co=strip(d,3);top=limit//(x*co*(2*P**i-1));power=9;e=2
        while power<=top:
            if e>=k:assert evidence(rows+((3,e),),pres-{3},ban,i)
            e+=2;power*=9

def main():
    assert __debug__
    ap=argparse.ArgumentParser();ap.add_argument('--intersection',type=Path,default=H/'Intersection.json');args=ap.parse_args()
    reg=load_registry(L/'Registry.json')
    _,_,env,primes=verify_7_history();window58(env,primes,reg)
    cert=(L/'Certificates'/'P7f58.partial.v22').read_text(encoding='ascii')
    digest=sha256(cert.encode('ascii')).hexdigest()
    assert digest=='203059db66f6713457639e07ab744543e65edd6ac8f931c39677c0dd0055a8bd'
    seed=f'V22SEED1\nbound 2400\nexact 7 18\nexact {P} 58\nban 19\n'
    r=Verify.verify_summary(seed,cert,registry=reg,collect_open=True)
    export=json.loads((H/'OpenLeaves.json').read_text());receipt=json.loads(args.intersection.read_text())
    assert not r.proved and r.closed_leaves==export['closed_leaves']==16453
    assert digest==export['certificate_sha256_lf'] and seed==export['seed']
    assert r.open_leaves==export['open_leaves']==len(export['leaves'])==len(receipt['entries'])==667
    assert len(r.open_lines)==len(r.open_depths)==len(r.open_queries)==667 and len(set(r.open_lines))==667
    assert receipt['window_indices']==list(range(51,58))
    baseline=Counter();counts=[Counter() for _ in range(7)];remaining=[]
    for idx,(state,lineno,depth,l,rec) in enumerate(zip(r.open_queries,r.open_lines,r.open_depths,export['leaves'],receipt['entries'])):
        assert (idx,lineno,depth)==(l['index'],l['line'],l['depth']) and (idx,lineno)==(rec['index'],rec['line'])
        check(l,state,rec);baseline[rec['baseline']]+=1
        for n,kind in enumerate(rec['windows']):counts[n][kind]+=1
        if 'open' in rec['windows']:remaining.append(idx)
    assert baseline==receipt['baseline']=={'fixed-euler':246,'base-size':269,'baseline-open':152}
    assert counts==receipt['window_counts'] and remaining==receipt['open_leaves']
    assert [c['open'] for c in counts]==[62,59,53,51,48,43,40] and len(remaining)==62
    print(json.dumps(dict(replayed=len(r.open_lines),baseline=baseline,open_by_window=[c['open'] for c in counts],distinct_open=len(remaining))))

if __name__=='__main__': main()
