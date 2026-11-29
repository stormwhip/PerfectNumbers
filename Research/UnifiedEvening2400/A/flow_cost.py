"""Joint input valuation / exponent upper bounds, valid independent of feasible forests."""
import sys,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify import row,rows,S
for rr in rows:
    t,h,X,L,D,c=row(*rr);E=math.prod(q**a for q,a in zip(t,c));sigma=math.prod(S(q,a) for q,a in zip(t,h));n=E*L*sigma;d=2*10**2400*X
    k=len(str(n))-len(str(d));k-=int(n*10**max(0,-k)<d*10**max(0,k));sig=n*10**max(0,3-k)//(d*10**max(0,k-3))
    print(rr,'J_inside strictly exceeds',sig,'* 10^',k-3)
