"""Linear Euler, 3|N: independently replay A's conditioned trees and all even tails.
For positive s the additional four-prime guard needs its own separate verification.
"""
import json,sys
from fractions import Fraction as F
from math import prod
from collections import Counter
from FifthCheck import A,H,factor,prime,sig

def check(loc,k,lo=0):
    inside=loc=='in'; assert not inside or not k
    if k:
        # If <=3 factors in A: one supplies <=5. Others: <=163 or <=258;
        # high ordinary bases carry an extra copy costing 10^7 * 7^(u-4).
        for s in range(lo,k+1):
            for a in (0,1,2):
                missing=906-s-5-258*a-163*(2-a);assert missing>0
                assert 7**(906+2*missing)*A*max(5,2*7**s-1)*(10**7*7**254)**a>10**2400*579125
    suffix=f'from{lo}' if lo else '';base=10**(62 if inside else 55);tree=json.loads((H/f'lin{loc}{k}{suffix}.json').read_bytes());counts=Counter()
    nulls=[]
    def visit(tree,rows,forced):
        if tree is None:
            assert loc=='out' and k==32 and lo==0 and not forced;nulls.append(rows.copy());return
        assert not set(rows)&forced; avail=set() if inside or 1 in rows.values() else {p for p in forced if p%4==1 and (p+1)%7**lo==0 and (p+1)%7**(k+1)!=0}
        has=inside or 1 in rows.values();cost=prod(factor(p,j) for p,j in rows.items())*prod(factor(p,2) for p in forced)
        def ratio(ordinary=None):
            return min([cost/(base*(1 if has else 7**k))]+[cost/factor(q,2)*factor(q,1)/base for q in avail-{ordinary}])
        def abund(p,h):return F(sig(p,h),p**h)
        ab=abund(7,906)*prod(abund(p,h) for p,h in rows.items())*prod(abund(p,2) for p in forced)*min([F(1)]+[abund(q,1)/abund(q,2) for q in avail]);
        if tree is True:
            assert ratio()>1 or ab>2 or 19 in set(rows)|forced;counts['finite_leaves']+=1;return
        p,h=tree['p'],tree['stop'];assert p in forced and h%2==0 and h>=2 and p**(h-2)*ratio(p)>(h+1)**2 and p*(h+1)>h+3
        exp=set(range(2,h,2))|({1} if p in avail else set());assert exp==set(map(int,tree['row']));counts['nodes_tails']+=1
        for j in exp:
            fs,n=tree['row'][str(j)];assert len(set(fs))==len(fs) and all(prime(t) and t!=7 and A%t and sig(p,j)%t==0 for t in fs)
            visit(n,{**rows,p:j},(forced|set(fs))-set(rows)-{p})
    visit(tree,{}, {3});
    if k==32 and not lo and loc=='out':assert sorted(nulls,key=len)==[{3:2,13:1},{3:2,13:2,61:2,97:1}];print('two exact transitions to SmallCheck')
    else:assert not nulls
    print(loc,k,counts)
if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    if len(sys.argv)>1:check(sys.argv[1],*map(int,sys.argv[2:]))
    else:check('in',0);check('out',0)
