"""Negative proof guards for the exterior positive-root packet."""
from fractions import Fraction
from math import gcd
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from Verify import net_tree, typed_pocklington
from Caps import P,S, admissible_classes, lifts, n, need, rate_caps


def reject(action,tag):
    try:action()
    except ValueError as x:need(tag in str(x),f'expected {tag}, got {x}')
    else:raise ValueError(f'accepted invalid certificate ({tag})')


def test():
    g,rows=admissible_classes()
    need(10**53<g<10**54 and g==rate_caps(),'global Nielsen cap')
    need(len(rows)==23 and max(b for rr in rows.values() for _,_,b in rr)==19020681547594,'Hensel cap')
    for t in P,S:
        for j in range(1,7):
            m=t**j
            roots=lifts(t,j)
            need(len(set(roots))==4 and all((r-1)%t and (r+1)%t and (r**6-1)%m==0 for r in roots),
                 'root class integrity')
    need(net_tree(389064173,[],True,n.prime)==Fraction(1),'empty forest neutral')
    reject(lambda:net_tree(389064173,[[3,0,{}]],True,n.prime),'illegal owner')
    reject(lambda:net_tree(389064173,[[389064173,0,{}]],False,n.prime),'illegal owner')
    reject(lambda:net_tree(389064173,[[138902479,0,{}]],False,n.prime),'illegal owner')
    reject(lambda:net_tree(389064173,[[13,0,{}]],False,lambda _:False),'illegal owner')
    reject(lambda:typed_pocklington([[3,True,2,[]]]),'exact integers')
    reject(lambda:typed_pocklington([[5,1,2,[[3,1,2.0,[]]]]]),'exact integers')
    print('PASS outer positive cap, Hensel, ownership and Pocklington-type regressions')


if __name__=='__main__':
    test()
