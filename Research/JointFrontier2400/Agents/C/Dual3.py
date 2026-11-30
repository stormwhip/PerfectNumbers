"""Integer-only verifier of a scaled (1/32-bit) budget transfer certificate."""
from pathlib import Path
import sys,json,gzip
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'UnifiedEvening2400'/'E'/'Deep3'));from PositiveBound import *
from collections import Counter
from collections import defaultdict
from functools import lru_cache

def check(L,allrefund=False):
 S=primes(L);P={p for p in S if p%3==1 and p not in BAN and all(geom(p,2)%b for b in BAN)}; K=L*L; path=Path(__file__).resolve().parent/f'Dual{L}.json.gz';ls=json.loads(gzip.decompress(path.read_bytes()));kids=defaultdict(dict);inc=Counter();out=Counter()
 prime_set=set(S);trial=primes(isqrt(max(max(p,t) for p,t,w in ls)))
 @lru_cache(None)
 def isp(x):
    assert x>3 and x<10**12 and x not in BAN and A%x and x%3==1
    if x<=L:return x in prime_set
    for a in trial:
        if a*a>x:return True
        if x%a==0:return False
    return True
 @lru_cache(None)
 def off(t):return any((t*t+t+1)%b==0 for b in BAN)
 for p,t,w in ls:
    assert t not in kids[p] and type(w)==int and 0<w<10000 and isp(p) and isp(t) and not off(p) and (p*p+p+1)%t==0
    kids[p][t]=w;inc[p]+=w;out[t]+=w
 # Rounding the LP can violate an exterior supplier's inequality by a few ticks; monotonically decrease debits until every balance holds.
 back=defaultdict(list)
 for p,t,w in ls:back[t].append(p)
 def cap(t):
    if off(t):return (t**128).bit_length()-1
    n=t**64
    base=n.bit_length()-1
    if t not in P:return min(base,inc[t]+(n//(K**32)).bit_length()-1)
    return base
 while True:
    changed=0
    for t in list(out):
        b=cap(t);assert b>=0
        for p in back[t]:
            if out[t]<=b:break
            cut=min(kids[p][t],out[t]-b);kids[p][t]-=cut;inc[p]-=cut;out[t]-=cut;changed+=cut
    if not changed:break
 for t in out:
    assert 2**out[t]<=t**(128 if off(t) else 64)
    if t not in P and not off(t):assert t>L and (K**32)<<out[t] <= (t**64)<<inc[t]
 def shift(p,n):
    diff=inc[p]-out[p];nn=(n**32); nn=(nn<<diff) if diff>=0 else nn>>-diff
    for _ in range(5): nn=isqrt(nn)
    return nn
 vals=[]
 for p in sorted(P):
    j=1;last=0
    while True:
        e=3**j-1;raw=p**(e-last)
        if raw>=K or any(geom(p,e)%b==0 for b in BAN):break
        if j==1:raw=min(K,shift(p,p*p))
        assert raw>0;vals.append(raw);j+=1;last=e
 M=[1,*accumulate(sorted(vals+[K]*856)[:856],int.__mul__)];refund=1<<((max(out.values())+31)//32)
 if allrefund:
    # If the offending emitter is one charged child, the full refund upper bound can be truncated: treat lost inherited credit at each *small* parent by discarding its whole first-unit price down to its unbonused post-debit price. Large parents may need to return part of their K; use direct edge amount there instead. Either comparison is valid, so keep the smaller one per edge.
    rmax=1
    for t,ps in back.items():
        # Removing an emitter-child's payments affects only its immediate parents; upper bound the price distortion, rounding ratios upward.
        rr=1
        for p in ps:
            cost=1<<((kids[p][t]+31)//32)
            if p in P:
                diff=inc[p]-kids[p][t]-out[p];y=p**64;y=(y<<diff) if diff>=0 else y>>-diff
                for _ in range(5):y=isqrt(y)
                # Without this incoming credit the virtual balance can be below one; then the ratio shortcut is unavailable (direct refund still safe).
                if y>=1:cost=min(cost,(min(K,shift(p,p*p))+y-1)//y if y< K else 1)
            rr*=cost
        rmax=max(rmax,rr)
    refund=min(refund,rmax)
 return M,refund,len(ls)

if __name__=='__main__':
 L=int(sys.argv[1]);M,u,n=check(L);print(L,n,u,[(s,ceiling(s,17140000000002,514200000000002,M)) for s in range(740,756)],flush=True)
