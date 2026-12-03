"""Diagnostic census only: no satellite pricing or q bound in this band."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Cofactor import caps
from PureTail import BAN,D,P,S,W,X,gcd,mr_witness,phi,prime64
from Tail import iroot


def first(lo,hi,test):
    while lo<hi:
        m=(lo+hi)//2
        if test(m):hi=m
        else:lo=m+1
    return lo


def geometry(lower,upper,c):
    for h in (range(4,40,2) if c==1 else (c-1,)):
        d=h+1
        if not prime64(d):continue
        hi=min(10**8,iroot(W//lower,h))
        lo=first(3,hi+1,lambda r:phi(d,r)>=c*lower)
        end=first(lo,hi+1,lambda r:phi(d,r)>=c*upper or phi(d,r)*r**h>c*W)
        for r in range(lo|1,end,2):
            if c>1 and r%c!=1:continue
            v=phi(d,r)
            assert v%c==0
            q=v//c
            assert lower<=q<upper and q*r**h<=W
            yield r,h,q,v


def acceptable(r,h,q,v):
    return (r not in (P,S) and gcd(r,BAN)==1 and prime64(r) and q%4==1
            and gcd(v*(q+1),BAN*P*S)==1 and gcd(q,D*X)==1)


def band_rows(lower,upper):
    for c in (1,5):
        for r,h,q,v in geometry(lower,upper,c):
            if acceptable(r,h,q,v):yield c,r,h,q


def main():
    assert __debug__
    _,_,upper=caps()
    lower=4*10**25
    rows=[]
    for c in (1,5):
        raw=scoped=passed=0
        windows={}
        for r,h,q,v in geometry(lower,upper+1,c):
            raw+=1
            a=windows.setdefault(h,[h,r,r,0]);a[2]=r;a[3]+=1
            if not acceptable(r,h,q,v):continue
            scoped+=1
            if not any(mr_witness(q,a) for a in range(2,38)):passed+=1
        rows.append(dict(cofactor=c,raw=raw,scoped=scoped,passes_strong_tests=passed,windows=list(windows.values())))
    assert [(a['raw'],a['scoped'],a['passes_strong_tests']) for a in rows]==[(73474,4691,389),(21866,1229,126)]
    print(json.dumps(rows,sort_keys=True),flush=True)

if __name__=='__main__':main()
