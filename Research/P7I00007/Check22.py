"""Independent high-Euler cut by distributing q-adic demand among disjoint subtrees."""
from itertools import product
from fractions import Fraction
from math import prod
from pathlib import Path
import sys

H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from CheckForest import certifier, packet, P, B, order_costs


def main():
    assert __debug__;h=22;X=7**18*P**h;D=419*sum(P**j for j in range(h+1))
    roots=[47,419,15227,134310838217021549640231207000497]
    g=packet(H/'H22/Packet.json'); prime,_=certifier({'pock':packet(H/'Forest/Grown.json')['pock']|g['pock']})
    tree={r:[] for r in roots}; nodes=set(roots)
    for child,parent in g['edges']:
        assert child not in nodes;nodes.add(child);tree.setdefault(parent,[]).append(child)
    order=list(roots)
    for z in order:order.extend(tree.get(z,()))
    assert set(order)==nodes and len(order)==len(nodes) and all(D%r==0 for r in roots)
    loss=order_costs();m={}
    for p in reversed(order):
        prime(p);assert p not in (2,7,19,P) and pow(p,247,P)!=1
        # Direct exhaustive exponent scan, prune child's cost only after the
        # individual naked power reaches the incumbent. No search depth cutoff.
        v=p*p;best=B+1
        while v<best:
            sig=(v*p-1)//(p-1)
            if sig%19:best=min(best,v*prod(m[c] for c in tree.get(p,[]) if not sig%c))
            v*=p*p
        m[p]=best
    result={}
    for ii,ee in packet(H/'Transfer.json')['22']['windows'].items():
        i=int(ii);q=2*P**i-1;c=h-1-i
        if any(z>=q for z in order):result[ii]=ee;continue # do not delete Euler positions
        for e in ee:
            # q^e | sigma(Y)*product sigma(tree_j), v_P(sigma(Y))=c.
            # Each full subproduct has sigma(W)<=2W, even with arbitrary
            # overlap of its sigma with other sigma outputs. Component masses
            # themselves are pairwise coprime; no unpaid cofactor is charged.
            best=None
            for counts in product(range(e+1),repeat=len(roots)):
                t=e-sum(counts)
                if t<0:continue
                ym=max(Fraction(q**t*P**c,2),Fraction(P**(12*c),loss(c)))
                forest=prod(max(Fraction(q**j,2),m[r]) for j,r in zip(counts,roots))
                n=X*q**e*ym*forest
                best=n if best is None else min(best,n)
            if best<=B:result.setdefault(ii,[]).append(e)
    print('h22 survivors after exact subtree supply allocation:',result)
    assert result=={str(i):[1] for i in range(11,22)}

if __name__=='__main__':main()
