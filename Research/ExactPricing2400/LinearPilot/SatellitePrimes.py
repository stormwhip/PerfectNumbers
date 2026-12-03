"""Cold primality for exact satellite input factors outside deterministic MR64."""
from functools import lru_cache
from math import prod,gcd
from SmallBudget import prime

CERT={
40911050578149780601:((2,3,7),(3,1,2),(5,2,2),(11,1,2),(13,1,2),(37,1,2),(43,1,2),(139,1,2),(631,1,2),(3416953,1,2)),
3754733257489862401973357979128773:((2,2,2),(3,1,5),(11,2,2),(61,1,2),(71,1,2),(547,1,2),(1093,1,2),(2664097031,1,2),(374857981681,1,2)),
154522673919080310634923725508989347:((2,1,2),(3,1,11),(7,1,2),(13,1,2),(43,1,2),(47,1,2),(67,1,2),(271,1,2),(7793,1,2),(732541,1,2),(15349897,1,2),(88013053,1,2)),
398341412240537151131351:((2,1,7),(5,2,2),(11,1,2),(23,1,2),(229,1,2),(547620341,1,2),(251101831,1,2)),
}


def pocklington(n,rows):
    ts=[p for p,e,a in rows]
    if len(ts)!=len(set(ts)) or not all(2<=p<2**64 and e>0 and prime(p) for p,e,a in rows):return False
    f=prod(p**e for p,e,a in rows)
    return n>2 and (n-1)%f==0 and f*f>n and all(1<a<n and pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//p,n)-1,n)==1 for p,e,a in rows)


@lru_cache(None)
def certified(n):
    if n<2**64:return prime(n)
    return pocklington(n,CERT.get(n,()))
