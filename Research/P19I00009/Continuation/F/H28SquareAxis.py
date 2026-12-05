"""Exact secondary split for the primary square, with certified output factors."""
import json
from math import prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import H28Low as H
import FactorAxes as A
from H26 import registry

SEVEN = (41447354016787632038354321, 22880679891683547003560356020862674309365003705500888766314349825037698039971426722019350000854207)
NINE = (3, 19603819, 516340080703, 2523571955468639407, 15158565540504944642683, 816383390771268123030964001068659706007894499610821033256396513)
FIVE = (5,11,120391,5342611421991361776494457357705761,272856010086527325705795171855611576783221)
PRIMARY = (7,13,5169391261,10284182936117629947679)


def setup():
    rows, sp, hints, abundance, remaining = H.build(2)
    assert sp['spectrum'] == [1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21]
    assert sp['first_unaffordable'] == 43 and abundance == [14]
    reg = registry(tuple(HERE/n for n in ('H28Primes.json','H28ExtraPrimes.json','H28SecondaryPrimes.json','H28QuarticPrimes.json')))
    def cert(q):
        return reg(q) or (str(q) in A.PRIME_BOOK and A.verify_prime(q,A.PRIME_BOOK,reg))
    H.O.owner_registry = lambda: cert
    assert H.R.C.sigma(H.Q,4)==prod(FIVE)
    factors = (*PRIMARY,*SEVEN,*NINE,*FIVE,*A.H28_FACTORS)
    assert all(cert(q) for q in (*factors,*hints))
    assert H.R.C.sigma(H.P,2)%prod(PRIMARY)==0
    assert H.R.C.sigma(H.Q,6)==prod(SEVEN)
    assert H.Q**6+H.Q**3+1==prod(NINE)
    assert H.R.C.sigma(H.Q,2)==prod(A.H28_FACTORS)
    return rows,sp,(*hints,*factors),abundance,remaining


def check():
    r,sp,h,c,o=setup()
    scope=[12,28,H.P,2]
    leaves=[]
    for j in sp['spectrum']:
        w={**r,H.Q:j}; path=scope+[H.Q,j]
        if j==2: continue
        if j in c:
            abundance,_,_=H.cheap(w,h)
            assert abundance>2
            leaf=dict(why='abundance',gap=abundance.numerator-2*abundance.denominator)
        elif j==1:
            p=PRIMARY[-1]; axis=A.exact_split(w,p,list(range(2,19,2)))
            children=[A.close_leaf({**w,p:e},path+[p,e],h) for e in axis['spectrum']]
            assert all(x['closed'] for x in children)
            leaf=dict(why='forced_axis',split=axis,children=children)
        elif j==4:
            leaf=A.close_leaf(w,path,h)
            assert leaf['closed']
        else:
            z=H.pr(r,h,j);assert z['closed']
            leaf=dict(why=z.get('why') or 'no_linear_positions',floor=z.get('floor'),
                      interior=z.get('interior'),exterior=z.get('exterior'))
        leaves.append(dict(**{**leaf,'scope':path,'closed':True}))
    closed=[x['scope'][-1] for x in leaves]
    assert set(sp['spectrum'])-set(closed)=={2}
    return dict(scope=scope,split=sp,excluded=closed,remaining=[2],leaves=leaves)


if __name__=='__main__':
    print(json.dumps(check()))
