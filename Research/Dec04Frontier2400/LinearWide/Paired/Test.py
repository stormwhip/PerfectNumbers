"""Bad endpoint, Euler-refund, and position-shape regression controls (stdlib)."""
import gzip
import itertools
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
from Positions import require,path,verify,parameters
from NetGrid import near,internal_min,original_block,P,S
from Sparse import roots_power
from math import prod

def test():
    for costs in itertools.product((1,3,7),repeat=4):
        for mask in range(16):
            ambiguous=[costs[i] for i in range(4) if mask>>i&1]
            actual=[prod(costs)]+[prod(costs)//v for v in ambiguous]
            require(min(actual)==prod(costs)//max([1,*ambiguous]),'Euler max-refund not min over configurations')
    require(3*7//7==3 and 3*7//7!=3*7 and 3*7//7!=3*7//(3*7),'refund control')
    # Half-open endpoint when 2M exactly divides the cap, including the last k.
    require((2*31*3)//(2*31)==3 and 2*31*3-1<186,'strict cap endpoint')
    require(near()[(2,1)]==[(1,7),(3,11),(5,3),(9,13),(13,1117),(15,7)],'near exhaustive factors changed')
    for key,i,j in [('A',0,5),('C',1,5),('C',8,2),('C',10,1)]:
        ell=269 if key=='A' else 103;m=P**i*S**j;z=internal_min(key,i,j);lo=max(5*10**12,2*m-1)
        require(z>=lo and z-4*ell*m<lo and z%m==m-1 and z%(4*ell)==1,'internal CRT endpoint')
    file=path(('C',0,27));r=json.loads(gzip.decompress(file.read_bytes()));require(verify(r)==20,'C27 receipt')
    r[3][1].pop()
    try: verify(r)
    except ValueError:pass
    else:raise ValueError('missing reciprocal endpoint accepted')
    from Bounded import path as bp,verify as bv
    row=json.loads(gzip.decompress(bp(130,'A',0,14).read_bytes()));require(bv(row)==1,'bounded control')
    row[0]=120  # expanding the allowed q interval must invalidate a short certificate
    try:bv(row)
    except ValueError:pass
    else:raise ValueError('conditional bounded certificate debited at weaker K')
    # Sparse proof must not assume that all named partners necessarily have an
    # even target order: the exact negative C sign is essential at j>0.
    require(pow(-1,807,3229)!=1 and pow(1,807,3229)==1,'positive sign regression')
    for c in (1,3,5,9):
        roots=roots_power(c,1,2);require(all((pow(v,c,S*S)+1)%(S*S)==0 for v in roots) and
           {v%S for v in roots}=={x for x in range(1,S) if (pow(x,c,S)+1)%S==0},'simple roots lost')
    print('PASS refund, near endpoints, CRT, sparse orders, incomplete position certificate refused')
if __name__=='__main__':test()
