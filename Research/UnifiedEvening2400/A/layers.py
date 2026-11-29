"""Classify pure odd prime-index top factors Phi_l(y), y odd >1."""
import sys,json,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify import row,rows,S,pure

def test(P,l):
    # Monotone integer bisection. y^(l-1)<P, so initial upper bound is strict.
    if P<S(3,l-1):return None
    lo=2;hi=1<<((P.bit_length()+l-2)//(l-1))
    while hi>lo+1:
        mid=(lo+hi)//2
        if S(mid,l-1)<=P:lo=mid
        else:hi=mid
    return lo if lo%2 and S(lo,l-1)==P else None

def solve(rr):
    tar,h,X,L,D,cap=row(*rr); B=10**2400; primes=[l for l in range(5,5100,2) if all(l%p for p in range(2,math.isqrt(l)+1)) and any((q-1)%l==0 for q in tar)]
    assert 3**5099>B # lengths possibly one larger than h, hence l>=5101 impossible
    result={}
    for l in primes:
        grid=[(q,min(1,c) if q==l else c) for q,c in zip(tar,cap) if (q==l or (q-1)%l==0) and c]
        if l not in tar:grid.append((l,1)) # allow the index prime freely as leakage
        pp=[1];hits=[]
        for q,c in grid:pp=[n*q**a for n in pp for a in range(c+1)]
        for P in pp:
            x=test(P,l)
            if x:hits.append(x)
        result[l]=[len(pp),hits]
    return result
if __name__=='__main__':print(json.dumps({str(rr):solve(rr) for rr in rows},indent=2))
