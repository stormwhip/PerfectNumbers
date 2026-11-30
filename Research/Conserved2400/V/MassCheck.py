"""Minimize actual off-mother ordinary powers over the complete A-tree, including tails.
Supplies outer-emitter cutoff and an independent benchmark, not a full High.py replay.
"""
from math import prod
from fractions import Fraction
from FifthCheck import H,sig,prime,A
from itertools import chain
import json
B=10**2400;X=7**906;M=7**48;C=10**7

def main():
    tree=json.loads((H/'linout115from3.json').read_bytes());labels=set();best=B+1
    def visit(n,rows,owed):
        nonlocal best
        used=set(rows)|owed;f=prod(p**j for p,j in rows.items())*prod(owed)**2
        if n is True:
            if 19 not in used and sig(7,906)*prod(sig(p,j) for p,j in rows.items())*prod(sig(p,2) for p in owed)<=2*X*f:best=min(best,f)
            return
        p=n['p'];h=n['stop'];assert p in owed and h%2==0 and h>=2;best=min(best,f*p**(h-2));labels.update(used)
        for j in range(2,h,2):
            ls,c=n['row'][str(j)];assert all(prime(l) and l!=7 and A%l and sig(p,j)%l==0 for l in ls);labels.update(ls);visit(c,{**rows,p:j},(owed|set(ls))-{p}-set(rows))
    visit(tree,{}, {3});assert len(labels)==6409 and all((p+1)%7**116 and (p*p+p+1)%7**5 for p in labels);assert 3**5101>B and 7**5>5101 and A%5==2
    # All true completions containing a high-s emitter admit the disjoint mass best.
    out=[s for s in range(162,680) if 2*X*A*best*C*(2*7**s-1)**2*M<=3*B]
    assert out==list(range(162,396));print('L',best,'external emitter maximal remaining 395')
if __name__=='__main__':
    assert __debug__;main()
