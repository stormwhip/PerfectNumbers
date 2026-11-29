"""Exact cheap-atom allowance in a multiplicative factorization of odd length."""
import json,sys,math
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here));from verify import rows,row
res=json.loads((here/'mixed.json').read_text(encoding='utf-8-sig'))['rows']
for rr in rows:
    tar,h,X,L,D,cap=row(*rr);out=[]
    for z in res[str(rr)]:
        if not any(z[3:]):continue
        x=z[0]
        for p in range(3,x+1,2):
            if x%p or any(p%j==0 for j in range(2,math.isqrt(p)+1)):continue
            k=0;n=x
            while n%p==0:n//=p;k+=1
            if n==1 and k%2:out.append((p,k,z[3:]))
            break
    assert len(out)==len(set(p for p,k,v in out));allflow=[sum(v[i] for p,k,v in out) for i in range(4)];inside=[sum(v[i] for p,k,v in out if D%p==0) for i in range(4)]
    print(rr,allflow,inside,'higher cheap',[(p,k) for p,k,v in out if k>1]);assert allflow==[26,0,0,0]
