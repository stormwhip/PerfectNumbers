"""Exact f12 h26 named-owner and small abundant support scout."""
import json,sys
from math import prod
from fractions import Fraction
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H42 import E,O,R,S,seed,registry
from Roles import known
from Close64 import exact_split,part

F={3:(3,7,7,829,138739),9:(3,37,42003469,10191858769,101704394863),27:(3,)}
P,Q=854308671269,101704394863
V=R.C.valuation


def check():
    assert __debug__
    r=registry(());O.owner_registry=lambda:r;assert all(r(p) for ps in F.values() for p in ps)
    assert all(part(S,d)==prod(F[d]) for d in (3,9))
    assert V(part(S,27),3)==1 and R.C.sigma(S,26)==prod(part(S,d) for d in F)
    rows=seed(26);X,out,D=E.state(rows);ns=known(rows,D,(*[p for ps in F.values() for p in ps],P,Q))
    a=Fraction(out,X);rat=[];I=lambda q,h:Fraction(R.C.sigma(q,h),q**h)
    for p in ns:
        c=V(D,p);e=c+c%2;ip=I(p,e);a*=ip
        if p%4==1:rat.append(I(p,c+(1-c)%4)/ip)
    amin=a*min([Fraction(1),*rat]);ps=exact_split(rows,P,E.split(rows,P));qs=exact_split(rows,Q,E.split(rows,Q))
    assert V(D,3)==3 and V(D,7)==2 and len(ps['spectrum'])==37 and len(qs['spectrum'])==27
    return dict(scope=[12,26],primary=ps,other_mandatory=qs,named=ns,min3_even_height=4,min7_even_height=2,
                abundance_lower=amin.numerator//amin.denominator,closed=False)

if __name__=='__main__':print(json.dumps(check()),flush=True)
