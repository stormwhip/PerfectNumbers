"""Classify every low-leakage primitive odd-prime layer, not just Phi_3."""
import sys,json,math
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from verify import row,rows,S
from layers import test

def solve(rr):
    tar,h,X,L,D,cap=row(*rr);B=10000;res={}
    for l in range(5,5100,2):
        if any(l%p==0 for p in range(2,math.isqrt(l)+1)):continue
        grid=[(q,min(1,c) if q==l else c) for q,c in zip(tar,cap) if (q==l or (q-1)%l==0) and c]
        if not grid:continue # study only nonzero target supply
        W=[1]
        for p in range(2*l+1,B+1,2*l):
            if p in tar or any(p%j==0 for j in range(2,math.isqrt(p)+1)):continue
            prev=W[:];z=p
            while z<=B:
                W.extend(w*z for w in prev if w*z<=B);z*=p
        pp=[1];hits=[]
        for q,c in grid:pp=[n*q**a for n in pp for a in range(c+1)]
        # specifically require at least one target factor, including possibly l itself
        pp=[n for n in pp if n>1]
        for P in pp:
          for E in ([1,l] if l not in tar else [1]):
            for w in W:
              v=P*E*w;x=test(v,l)
              if x:hits.append([x,w,E,P])
        res[l]=hits
    return res
if __name__=='__main__':
    for rr in [rows[1],rows[-1]]:print(json.dumps([rr,solve(rr)]),flush=True)
