"""Exact local compulsory-owner impossibility independent of receiver heuristics."""
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H30Joint import A,B,ROOT,PART,setup


def fixed_owner_impossible(rows,hints=()):
    assert __debug__ and sum(e%2 for e in rows.values())==1
    x,out,d=B.E.state(rows); c=B.R.C;cap=B.R.B//x;ext=cap//d
    hints=set(B.O.primes(3000))|set(hints)
    for q in sorted(hints):
        if d%q:continue
        assert q not in rows and B.O.owner_registry()(q)
        v=c.valuation(d,q);bad=[]
        for h in range(v+(v%2),cap.bit_length()+1,2):
            if q**(h-v)>ext:break
            z=c.sigma(q,h)
            w=next((r for r,e in sorted(rows.items()) if c.valuation(z,r)+c.valuation(out,r)>e),None)
            if w is None:break
            bad.append([h,w,c.valuation(z,w)+c.valuation(out,w),rows[w]])
        else:
            return dict(owner=q,valuation=v,conflicts=bad,cap_remaining_bit_length=ext.bit_length())
        if q**(h-v)>ext:return dict(owner=q,valuation=v,conflicts=bad,cap_remaining_bit_length=ext.bit_length())
    return None


def a12_p4_j13():
    r=setup();r[A]=12;r[B.P]=4;j=max(B.F[4]);c=B.R.C
    assert c.valuation(B.E.state(r)[2],j)==1 and 13 in B.E.split(r,j)
    r[j]=13
    return fixed_owner_impossible(r,(*ROOT,*B.BASE,*PART[12],*B.F[4]))


if __name__=='__main__':
    print(a12_p4_j13())
