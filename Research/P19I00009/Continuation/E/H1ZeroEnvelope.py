"""Uniform T/19/5 price envelope for the surviving no-three v5 mask."""
from fractions import Fraction
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1ZeroFiveAxisReplay import cover
from H1ZeroFiveAxis import census
from H1ZeroMarket import P,T,Q,B,sig_mod,max_power


def analysis():
    assert __debug__
    old=cover()['remaining']; outer=P.outer_capacity()
    J,H=17,29
    C=max_power(max_power(outer,3)+1,5)
    bases,work=census(outer,J,H,C); assert bases is not None
    # Named and anonymous non-exceptional powers have price at least one.
    # Every exception can claim its best compatible discount once, without
    # checking cross-source deficits (which safely weakens the bound).
    loss=Fraction(1); kept=[]
    for p in sorted(bases-set(P.F)-{3,5}):
        h=2; w=p*p; discount=Fraction(1)
        while w<=outer:
            if sig_mod(p,h,3):
                j=P.return_t(p,h)
                z19=sig_mod(p,h,Q**(H+1)); z5=sig_mod(p,h,5**(C+1))
                b=P.val(z19,Q) if z19 else H+1
                c=P.val(z5,5) if z5 else C+1
                if j<=J and b<=H and c<=C:
                    discount=min(discount,Fraction(w*w,(T**j*Q**b*5**c)**4))
            h+=2;w*=p*p
        if discount<1:
            kept.append(p)
            loss*=discount
    rows=[]
    for e in old:
        fixed={**P.F,5:e}; X,Y,D=P.state(fixed)
        assert D%3 and Y%3
        js,hq,e5=(fixed[p]-P.val(Y,p) for p in (T,Q,5))
        assert 0<=js<=J and 0<=hq<=H and 0<=e5<=e
        lb=X*X*(T**js*Q**hq*5**e5)**4*loss
        rows.append(dict(v5=e,closed=lb>B*B,floor=(len(str(lb.numerator//lb.denominator))-1)//2))
    closed=[r['v5'] for r in rows if r['closed']]
    remaining=[r['v5'] for r in rows if not r['closed']]
    assert sorted(closed+remaining)==old
    return dict(scope=[18,1,0],axis='v5',parent=old,work=work,rebate_bases=len(bases),discounted_bases=len(kept),
                closed=closed,remaining=remaining,rows=rows)


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--summary',action='store_true')
    x=a.parse_args(); z=analysis()
    if x.summary:
        z.pop('rows')
    print(json.dumps(z,sort_keys=True,separators=(',',':')))
