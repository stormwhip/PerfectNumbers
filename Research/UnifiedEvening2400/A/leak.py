"""Finite leakage summaries and a certified cut on the count of expensive internal rows."""
import json,sys
from math import isqrt
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from verify import row,rows
rows0=json.loads((here/'mixed.json').read_text(encoding='utf-8-sig'))['rows']
for rr in rows:
    tar,h,X,L,D,cap=row(*rr);ls=[z for z in rows0[str(rr)] if all(z[0]%p for p in range(2,isqrt(z[0])+1))];ls0=[z for z in ls if D%z[0]==0];aa=lambda zs:[sum(z[i] for z in zs) for i in range(3,7)]
    print(rr,'cheap all',aa(ls),'inside D',[(z[0],z[1],z[3]) for z in ls0],aa(ls0))
# If W_i>10000 then W_i>=10003 or higher. Preserve strict bound without rounding.
B=10**2400; tar,h,X,L,D,cap=row(*rows[-1]);k=0
while L*10001**(k+1)<=B:k+=1
print('fifth: number of all expensive rows <=',k)
