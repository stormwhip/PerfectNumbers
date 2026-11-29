"""Certify small practical excursions below the nominal cube threshold."""
import sys,json
from pathlib import Path
from math import gcd
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Divisors import divisors

def run():
    A=(31**269-1)//(30*3229); C=(3229**103-1)//3228; out=[]
    for n,l,k,im in ((A,269,10**9,0),(C,103,10**7,268)):
        rows=[]; stats=[];prev=im+1
        for j in range(102):
            for i in range(prev):
                m=31**i*3229**j;s=4*l*m
                if k*s**3<=n: continue
                r=1+4*l*((-2*pow(4*l,-1,m))%m)
                assert divisors(n,s,r,stats,fast=True)==[]
                rows.append([i,j]);prev=i;break
            if not prev:break
        out.append(dict(ell=l,denominator=k,front=rows,dyadic_boxes=sum(a for a,b in stats),linear_values=sum(b for a,b in stats)))
    return out
if __name__=='__main__':
    assert __debug__;print(json.dumps(run(),indent=2))
