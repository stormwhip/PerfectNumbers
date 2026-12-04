"""Discovery survey of the current (19,30) second cells; not a proof receipt."""
from fractions import Fraction
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parents[2]/'Dec04Frontier2400'; L=H/'Root1930/LeadCells'
sys.path[:0]=[str(H/'PairedAudit'),str(L)]
from Domains import r19
from Frontier import PRICES,OWNERS,TREES
from ExactState import O,R,state
from ManyTargets import cost

def residual():
    base=r19()['open_second'];rest={(f,h) for f,hs in base.items() for h in hs}
    rest-={(f,h) for d in (PRICES,OWNERS,TREES) for f,hs in d.items() for h in hs}
    rest-={(12,96),(1,70),(18,54),(18,52),(18,36),(18,50),(18,30),(1,68),(1,62),(18,21),(12,80),(12,82)}
    ans=sorted((f,h) for f,h in rest if f!=1)
    assert [sum(f==r for f,h in ans) for r in (2,12,18)]==[1,32,20]
    return ans

def floor(v):
    v=Fraction(v)
    n=v.numerator//v.denominator
    return len(str(n))-1 if n else -1

def hints(D):
    pool=set()
    for f in (R.HERE/'Registry.json', L/'OwnerPrimes.json', *L.glob('SplitPrimes*.json')):
        pool.update(map(int,json.loads(f.read_bytes())['ecpp']))
    return sorted(p for p in pool if D%p==0)

def survey(f,h):
    p,t=R.T,R.SECOND[f]; rows={19:30,p:f,t:h}; X,out,D=state(rows)
    hs=hints(D)
    v=cost(rows,(p,t),hs)
    return [f,h,floor(X*D),list(map(floor,v[:2])) if v else None,list(map(str,hs)),v[-1] if v else None]

if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    for f,h in sorted(residual(),key=lambda x:(-x[1],x[0])):
        print(json.dumps(survey(f,h)),flush=True)
