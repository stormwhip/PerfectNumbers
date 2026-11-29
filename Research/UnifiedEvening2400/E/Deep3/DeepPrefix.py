"""Exact full-depth E3 prefix; base-tariff and primitive premise are frozen proved lemmas.
Roughness must be replayed by compiling the historical Range.cpp; no binary is shipped.
"""
from math import gcd,isqrt
from pathlib import Path
from sys import path
from collections import Counter
from subprocess import run
import argparse
if not __debug__:raise RuntimeError('Run without -O')
HIST=Path(__file__).resolve().parents[3]/'AstraFinalAfternoon2400'/'Three'
path.insert(0,str(HIST))
from Root856 import tariff, primitive, B,X,A,W

def bound(s,R):
    M=tariff();Y=3**s;k=856-s;ri=[R**(2*i) for i in range(k+1)]
    def ok(m):
        q=2*Y*m-1;den=max(W,q)*(W//Y+4)
        for i,rr in enumerate(ri):
            u=X*q*M[k-i]
            if u*max(A*R,rr)>B or 2*u*q*rr>3*B:continue
            if u*q*Y*max(A,rr)<=B*den:return True
        return False
    if not ok(1):return 0
    lo,hi=1,2
    while ok(hi):lo,hi=hi,2*hi
    while hi-lo>1:
        m=(lo+hi)//2
        if ok(m):lo=m
        else:hi=m
    assert ok(lo) and not ok(hi);return lo

def sieve(n):
    a=bytearray(b'\1')*(n+1);a[:2]=b'\0\0'
    for d in range(2,isqrt(n)+1):
        if a[d]:a[d*d::d]=bytes((n-d*d)//d+1)
    return [i for i in range(2,n+1) if a[i]]

def scan(s,R,H):
    Y=3**s;k=856-s;room=B//(X*tariff()[k]);bad=3*7*11*13*19*31
    small=sieve(250000);rows=Counter(); assert H<10**9
    keep=bytearray(b'\1')*(H+1)
    def clear(i,d):
        if i<=H:keep[i::d]=bytes((H-i)//d+1)
    for p in [2,3,7,11,13,19,31]: clear(0,p)
    for p in small[2:]:
        assert p<2*Y-1
        clear(pow(2*Y,-1,p),p)
    lib=[]
    for o in range(5,5100,2):
        if R**(o-1)>room//(2*Y-1):break
        if o%3:lib.append((o,R**(o-1),[t for t in range(2,o+1) if o%t==0 and all(t%d for d in range(2,isqrt(t)+1))]))
    for m in range(1,H+1,2):
        if not keep[m]:continue
        q=2*Y*m-1;cap=room//q;ds=[(o,fs) for o,z,fs in lib if z<=cap and (q-1)%o==0]
        if not ds:rows['no-order']+=1;continue
        if pow(2,q-1,q)!=1:rows['Fermat']+=1;continue
        rows['subgroups']+=1
        for o,fs in ds:
            assert q**(o-1)>cap
            for g in range(2,512):
                u=pow(g,(q-1)//o,q)
                if pow(u,o,q)==1 and all(pow(u,o//t,q)!=1 for t in fs):break
            else:raise ValueError(('generator',s,m,o))
            r=1
            for j in range(1,o):
                r=r*u%q
                if gcd(j,o)!=1 or r<R or r%1714!=1 or r%12 not in (1,11) or r**(o-1)>cap:continue
                if A%r==0:raise ValueError(('open',s,m,o,r))
    print('FRONT',s,R,H,'max_order',lib[-1][0] if lib else None,dict(rows),flush=True)
    return rows

def main():
    ap=argparse.ArgumentParser();ap.add_argument('s',type=int);ap.add_argument('K',type=int);ap.add_argument('range_exe');a=ap.parse_args()
    assert 680<=a.s<=698 and 1<=a.K<=10**10
    R=2+1714*a.K
    v=run([str(Path(a.range_exe).resolve()),'3','857',str(a.K)],capture_output=True,text=True,check=True)
    f=v.stdout.strip().split();assert f[:5]==['PASS','3','857',str(a.K),str(R-1)] and int(f[5])>0
    print(v.stdout.strip(),flush=True);print('primitive',primitive(),flush=True)
    H=bound(a.s,R);scan(a.s,R,H)
if __name__=='__main__':main()
