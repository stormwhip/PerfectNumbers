"""Exact finite leakage W bound, all odd integer roots (not assumed prime)."""
from math import isqrt,gcd,prod
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify import row,rows

def solve(rr,B):
    tar,h,X,L,D,cap=row(*rr);W=[1]
    prime=[p for p in range(7,B+1,6) if all(p%j for j in range(2,isqrt(p)+1)) and p not in tar]
    for p in prime:
        acc=W[:];m=p
        while m<=B:
            acc.extend(n*m for n in W if n*m<=B);m*=p
        W=acc
    W.sort();mods=[64,63,65,11,17,23,29,31,37,41,43,47,53,59,61,67,71,73,79,83,89,97,101,103]
    masks=[]
    for m in mods:
        ok={(x*x+x+1)%m for x in range(m) if m!=64 or x%2}
        masks.append([sum(1<<i for i,w in enumerate(W) if (w*j)%m in ok) for j in range(m)])
    hits=[];allbits=(1<<len(W))-1
    for b in range(cap[1]+1):
     for c in range(cap[2]+1):
      for d in range(cap[3]+1):
       for e in (0,1):
        p0=tar[1]**b*tar[2]**c*tar[3]**d*3**e
        # Intersect W masks for all 19 exponents using periodic residues once per slice.
        opts=[allbits]*(cap[0]+1)
        for m,table in zip(mods,masks):
            j=p0%m
            for a in range(len(opts)):
                opts[a]&=table[j];j=j*19%m
        for a,bits in enumerate(opts):
            if not bits:continue
            P=p0*19**a
            while bits:
                low=bits&-bits;bits-=low;w=W[low.bit_length()-1];z=4*P*w-3;y=isqrt(z);x=(y-1)//2
                if x>1 and x%2 and y*y==z:hits.append([x,w,e,a,b,c,d])
    return sorted(hits)
if __name__=='__main__':
    bound=10000
    # Prefixes 2,5 dominate caps of 1 and 3/4 respectively; filter all coordinates exactly.
    hits={rr[2]:solve(rr,bound) for rr in (rows[1],rows[4])};out={}
    for rr in rows:
        *_,cap=row(*rr);out[str(rr)]=[z for z in hits[rr[2]] if all(a<=c for a,c in zip(z[3:],cap))]
    print(json.dumps({'W_max':bound,'rows':out},indent=2))
