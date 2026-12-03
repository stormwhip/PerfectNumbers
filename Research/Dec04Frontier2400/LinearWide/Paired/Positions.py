"""Exact direct/reciprocal divisor certificates for the internal linear Euler position."""
import argparse
import gzip
import json
import sys
from pathlib import Path
from math import gcd

HERE=Path(__file__).resolve().parent
CHGN=HERE.parents[2]/'CHGN2400'
sys.path.insert(0,str(CHGN))
from Verify import require, sides, verify_window, verify_class
P,S=31,3229
A=(P**269-1)//(30*S)
C=(S**103-1)//3228

def parameters(key,i,j):
    require(key in ('A','C') and type(i) is int and type(j) is int and 0<=i<=268 and 0<=j<=101 and i+j>0,'bad anchor')
    n,ell,base=(A,269,P) if key=='A' else (C,103,S)
    require(base%ell!=1 and all(ell%k for k in range(2,17) if k*k<=ell),'index premise')
    m=P**i*S**j; period=4*ell*m; r=1+4*ell*(-2*pow(4*ell,-1,m)%m)
    require(r%m==m-1 and r%(4*ell)==1 and gcd(r,period)==gcd(n,period)==1 and period**3<n<period**4,'CRT/geometry premise')
    return n,period,r


def discover(key,i,j,maxh):
    from Discover import admissible_window, lll_proof
    n,s,r=parameters(key,i,j); tables=[]
    for rs,lo,end in sides(n,s,r):
        rows=[]; tables.append(rows)
        while lo<=end:
            hi,h,u=admissible_window(n,s,rs,lo,end,maxh)
            proof=lll_proof(n,s,rs,lo,hi,h,u) if h else 'direct'
            require(proof is not None and not verify_window(n,s,rs,lo,hi,proof),'incomplete discovery')
            rows.append([hi,proof]);lo=hi+1
            require(len(rows)<=300,'discovery budget')
    return [key,i,j,tables]


def verify(row):
    key,i,j,tables=row;n,s,r=parameters(key,i,j)
    require(not verify_class(n,s,r,tables), 'real divisor')
    return sum(map(len,tables))


def path(t):return HERE/'Positions'/('%s-%03d-%03d.json.gz'%t)

def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser();p.add_argument('--discover',nargs=3,metavar=('BLOCK','I','J'));p.add_argument('--max-h',type=int,default=18);p.add_argument('--flint-dir',type=Path)
    a=p.parse_args()
    if a.discover:
        key,i,j=a.discover;t=(key,int(i),int(j));target=path(t)
        require(not target.exists(),'refuse to overwrite certificate')
        if a.flint_dir:sys.path.insert(0,str(a.flint_dir.resolve(strict=True)))
        row=discover(*t,a.max_h); windows=verify(row)
        target.parent.mkdir(exist_ok=True)
        with target.open('xb') as f:f.write(gzip.compress((json.dumps(row,separators=(',',':'))+'\n').encode('ascii'),mtime=0))
        print('PASS',t,windows,target.stat().st_size,flush=True)
    else:
        rows=[]
        for f in sorted((HERE/'Positions').glob('*.json.gz')):
            row=json.loads(gzip.decompress(f.read_bytes()));require(f==path(tuple(row[:3])),'wrong certificate filename'); rows.append(row[:3]); print('PASS',row[:3],verify(row))
        require(rows,'no cases')

if __name__=='__main__':main()
