"""Cold input-only return cut on the exact f46 second domain."""
import json
from math import prod
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
R4=HERE.parent/'Round4'
sys.path.insert(0,str(R4))
from LowSeven import B,C,Q,PrimeRegistry,child_domain,domain,least,sig,val

P=130039720772709680270917
MAX_LEN=5031


def input_return(rows):
    """Relax distinct bases; fill the Q-adic deficit with cheapest order classes."""
    assert Q>MAX_LEN and 3**MAX_LEN>B
    x=prod(p**h for p,h in rows)
    need=46-val(prod(sig(p,h) for p,h in rows),Q)
    assert 0<need<=46 and any(h%2 for p,h in rows)
    # No other Euler row is possible. For p=1 mod Q the return would
    # come from the length by LTE, but every length is less than Q.
    costs={}; orders=[]
    excluded=tuple(sorted({1,19,*(p for p,h in rows)}))
    for d in range(3,MAX_LEN+1,2):
        if (Q-1)%d:
            continue
        for k in range(1,need+1):
            # Reuse the frozen exact-order lift and least permitted odd base.
            # Composites >= 2**64 may survive, which only lowers the price.
            r=least(Q,d,k,(19,),excluded,True)
            assert r>1
            c=r**(d-1)
            if x*c>B:
                break
            if k==1:
                orders.append(d)
            costs[k]=min(costs.get(k,B+1),c)
    # Treat divisibility as lower bounds: a real source with valuation
    # a may pay any amount 1..a, ensuring exact total quota is reachable.
    dp=[1]+[B+1]*need
    for v in range(1,need+1):
        dp[v]=min([B+1]+[dp[v-k]*c for k,c in costs.items() if k<=v])
    return {'floor':len(str(x*dp[need]))-1,'quota':need,'orders':orders,'closed':x*dp[need]>B}


def replay():
    assert __debug__ and 46 in domain()[0]
    book=json.loads((R4/'CompulsoryF46.json').read_bytes())['ecpp']
    assert PrimeRegistry({str(P):book[str(P)]})(P)
    pre=[(7,24),(Q,46)]
    assert C.State(pre).D%P==0 and P not in dict(pre)
    ds,tail=child_domain(pre,(19,),P)
    evidence={g:input_return(r) for g,r in ds.items() if int(g)%2 and g!='21'}
    closed=[int(g) for g,v in evidence.items() if v['closed']]
    return {'first':46,'pivot':P,'domain':list(map(int,ds)),'tail':tail,
            'closed':closed,'open':[int(g) for g in ds if int(g) not in closed], 'evidence':evidence}


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    print(json.dumps(replay(),indent=2))
