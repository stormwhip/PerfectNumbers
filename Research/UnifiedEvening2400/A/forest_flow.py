"""Uniform lower bound on internally returned mass via a forest restricted to roots in D.
It never charges an external source or unknown descendant as a source!"""
from pathlib import Path
import sys,json,math
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from verify import row,rows,S,val
from extra_forest import packet,ck,prime
from fractions import Fraction

def calc(i):
    rr=rows[i];tar,h,X,L,D,cap=row(*rr);B=10**2400;A=math.prod(S(q,k) for q,k in zip(tar,h));E=math.prod(q**c for q,c in zip(tar,cap));br=packet['branches'][i];roots=[int(z) for z in br['roots']];base=E*L*A;den=2*B*X
    # J_I >= E L sigma(X)/(2BX) * prod p^(h_p-v_p(D)), across roots.
    # If all internal J_p bounded, one can test the proposed number of sources
    # by assuming internal return <=U^m. Bound topups first, no joint fee duplication.
    Cdir=here.parent/'C';fn='Fourth.json' if i==3 else 'AllFull.json';U=json.loads((Cdir/fn).read_text())['J_upper'];c=[val(D,z) for z in roots];
    grades={}
    for count in range(2,6):
        limit=U**count*den//base
        if limit<1:grades[count]={'forbidden':True};continue
        options={}
        for p,v0 in zip(roots,c):
            k=v0
            while p**(k-v0)<=limit:k+=1
            options[p]=[v0,k-1]
        grades[count]=dict(topup_max=limit,root_ranges=options)
    return dict(U=U,grades=grades)
if __name__=='__main__':
    print(json.dumps(calc(3),indent=2))
