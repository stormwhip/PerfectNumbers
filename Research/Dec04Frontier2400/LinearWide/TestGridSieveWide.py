"""Exact control for the optional enlarged compiled prefilter."""
import argparse
from math import gcd, isqrt
from pathlib import Path
import subprocess


def expected(m, cutoff, kmax):
    sieve=bytearray(b'\1')*(cutoff+1)
    sieve[:2]=b'\0\0'
    for p in range(2,isqrt(cutoff)+1):
        if sieve[p]:
            sieve[p*p::p]=b'\0'*(1+(cutoff-p*p)//p)
    mask=bytearray((kmax+1)//2)
    for p in range(3,cutoff+1,2):
        if sieve[p] and m%p:
            k=pow(2*m,-1,p)
            if not k%2:k+=p
            i=(k-1)//2
            if i<len(mask): mask[i::p]=b'\1'*(1+(len(mask)-1-i)//p)
    return [k for i in range(len(mask)) if not mask[i] and gcd(k:=2*i+1,7*11*19*31*3229)==1
            and pow(2,(q:=2*m*k-1)-1,q)==1]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('binary',type=Path)
    a=p.parse_args();exe=str(a.binary.resolve(strict=True))
    if not __debug__:raise SystemExit('assertions required')
    m=31**210*3229**70
    for limit,kmax in ((999,800),(100000,801),(1000000,802)):
        z=subprocess.run([exe,str(m),str(kmax),str(limit)],capture_output=True,check=True,text=True)
        rows=z.stdout.splitlines(); assert rows[-1]==f'COMPLETE {kmax}'
        assert list(map(int,rows[:-1]))==expected(m,limit,kmax)
    for args in (('1','4'), (str(m),'0'), (str(m),'16000001'), (str(m),'4','1000001')):
        assert subprocess.run([exe,*args],capture_output=True).returncode==2
    print('PASS exact progression/Fermat comparison and four refusals')


if __name__=='__main__':
    main()
