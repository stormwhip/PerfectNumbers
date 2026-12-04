"""Necessary exact Euler windows for the residual t=18 satellite scopes."""
from math import gcd
from pathlib import Path
import argparse,json,sys

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from Replay import B,Q,S,axis,base


def floor(i):
    return max(5,2*Q**i-1)


def positions(f,X,D,C):
    assert f%2==0 and D%C==0 and gcd(X,D)==1
    Y=D//C
    assert gcd(C,Y)==1 and C>1 and Y>1
    out={}
    # The linear return i=17 includes all larger true returns.
    for name,T in (('C405',C),('satellite_output',Y),('external',1)):
        eligible={}
        for i in range(18):
            R=floor(i)
            if i and T!=1:
                M=Q**i
                residue=(-T)%M or M
                if R*residue>T:
                    continue
            a=1
            # If Euler is outside D, it pays its full exponent beyond D.
            # If inside D, use only the mass beyond the maximum power that
            # could be paid by T. gcd(C,Y)=1 assures all overlap is in T alone.
            power=R
            while X*power<=B:
                if T==1:
                    mass=X*D*power
                else:
                    mass=max(X*D,X*(D//T)*power)
                if mass<=B:
                    eligible.setdefault(i,[]).append(a)
                else:
                    break
                a+=4
                power*=R**4
        if name=='external':
            # Some ordinary row outside X emits the Euler prime; fixed sigma
            # outputs cannot. Its gcd-overlap must exceed 2XD r_E^2/(3B).
            overlap=[i for i in eligible if 2*X*D*floor(i)**2>3*B]
            repeated=[i for i in overlap if 2*(X*D)**2*floor(i)**3>=3*B**2]
        out[name]=[ [i,max(aa)] for i,aa in eligible.items()]
    return out, overlap, repeated


def main():
    if not __debug__:
        raise SystemExit('assertions required')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('f',type=int,nargs='*',default=[1,2,4,22,30]);a=ap.parse_args()
    A,C=base(); store=axis(A,C)
    for f in a.f:
        X,D,_=store[f]
        if f%2:
            assert S%4==1 and S+1<Q
            report={'only_Euler':S,'capped_return':0,'Euler_exponent':f}
        else:
            w,o,r=positions(f,X,D,C)
            report={'position_envelopes_by_capped_return':w,'external_supplier_mandatory_overlap':o,
                    'external_supplier_needs_repeated_factor_of_D':r}
        print(json.dumps(dict(key=[19,18],t=18,f=f,scope='necessary_only',**report)))

if __name__=='__main__':main()
