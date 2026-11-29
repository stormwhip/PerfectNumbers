"""Only A-internal 3 suppliers use the stronger Rplus; the emitter, all A factors and A*R use R0."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from TwoLevels import *
import DeepPrefix as d
from math import prod
from pathlib import Path
from subprocess import run

def ceiling(s,R0,Rplus,M):
    y=3**s;k=E-s
    def ok(m):
        q=2*y*m-1;den=max(W,q)*(W//y+4)
        return any((u:=X*q*M[k-i])*max(A*R0,(v:=Rplus**(2*i)))<=B and 2*u*q*v<=3*B and u*q*y*max(A,v)<=B*den for i in range(k+1))
    lo,hi=0,1
    while ok(hi):lo,hi=hi,2*hi
    while hi-lo>1:
        x=(lo+hi)//2
        if ok(x):lo=x
        else:hi=x
    assert not ok(hi)
    return lo

def main():
    import argparse
    ap=argparse.ArgumentParser();ap.add_argument('--s',type=int,default=723);ap.add_argument('--openssl',action='store_true');a=ap.parse_args()
    assert a.s==723
    if a.openssl:
        from FastMod import pp
        d.pow=lambda x,e,n:pow(x,e,n) if e.bit_length()<64 else pp(x,e,n)
        q=2*3**723-1
        for x in [2,3,5,7]:assert d.pow(x,q-1,q)==pow(x,q-1,q)
    M,O,_,_=tree(30000);R0=17140000000002;Rp=10284*50000000000+2;d.tariff=lambda:M
    H=ceiling(a.s,R0,Rp,M);print('CONDITIONAL ON COMPLETE POSITIVE SIEVE',R0,Rp,H,flush=True)
    assert H==2145470
    assert dict(d.scan(a.s,R0,H))=={'Fermat':37883,'no-order':21716,'subgroups':1070}
if __name__=='__main__':main()
