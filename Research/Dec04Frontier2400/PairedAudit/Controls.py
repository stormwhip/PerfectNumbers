"""Boundary tests for finite order windows, CHGN direct/reciprocal endpoints and CRT lifting."""
import runpy,sys
from pathlib import Path
from math import gcd,isqrt
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Domains import r31
V=runpy.run_path(str(H.parents[1]/'CHGN2400/Verify.py'))

def toy(n,s,r):
    sides=[[],[]]
    for a,(res,lo,hi) in enumerate(V['sides'](n,s,r)):
        while lo<=hi:
            t=min(hi,lo+15);sides[a].append([t,'direct']);lo=t+1
    return sides

def main():
    for n in (13*17,17*17,7*41):
        s=12
        for r in (1,5,7,11):
            t=toy(n,s,r);got=V['verify_class'](n,s,r,t);want=[d for d in range(2,n+1) if n%d==0 and d%s==r];assert got==want
        # A missing direct or reciprocal endpoint may not be silently treated as empty.
        r=5;t=toy(n,s,r);idx=next(i for i,w in enumerate(t) if w);t[idx].pop()
        try:V['verify_class'](n,s,r,t)
        except ValueError:pass
        else:raise AssertionError('missing endpoint accepted')
    # Counterexample: higher cone is a superset test for q+1 divisibility, not necessarily an exact valuation.
    q=61;assert q%4==1 and (q+1)%31==0 and (q+1)%(31**2)!=0
    # Genuine double cubic case: sigma(79^2)=3*7^2*43. Distinct unramified 7 and 43
    # give M=7^2*43 >79, individually 7^2 and 43 <79. Hence the joint CRT cannot be omitted.
    z=79**2+79+1;assert z==3*7**2*43 and 79>max(7**2,43) and 79<7**2*43
    source=r31()['positive_q537_j_runs'];m={(i,j):2*31**i*3229**j for i,rs in source.items() for l,h in rs for j in range(l,h+1)}
    a={ij for ij,k in m.items() if 1<=10**536//k<=250000};b={ij for ij,k in m.items() if 1000000<10**537//k<=1100000};assert b<a and len(a)==19 and len(b)==4 and len(a|b)==19
    print('PASS reciprocal divisor/square-root endpoints, missing window rejection, and exact 4-of-19 overlap')
if __name__=='__main__':main()
