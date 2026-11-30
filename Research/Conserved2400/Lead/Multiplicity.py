"""Complete p-adic power-divisor exclusions for Phi_907(7). Discovery uses FLINT only.
Replay uses certified integral polynomials and no factorization or LLL library.
"""
from pathlib import Path
import sys,json,gzip
from math import gcd
from functools import cache
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(R/'UnifiedEvening2400/Lattice/SmallKeys'))
from Powers import verify,find
A=(7**907-1)//6
@cache
def root(n,c):
    lo=0;hi=1<<((n.bit_length()+c-1)//c)
    while hi-lo>1:
        mid=(hi+lo)//2
        if mid**c<=n:lo=mid
        else:hi=mid
    return lo

def run(c,t,generate=False):
    assert __debug__ and 2<=c<=110 and 1<=t<=906
    m=7**t;M=1814*m;rs=[pow(p,m//7,m) for p in (2,4)];assert len(set(rs))==2 and all((p*p+p+1)%m==0 for p in rs) and gcd(A,M)==1
    finder=find
    if generate and '--extended' in sys.argv:
        sys.path.insert(0,str(H));from LatticeGen import find as finder
    path=H/f'Mult-{c}-{t}.json.gz';book=[] if generate else json.load(gzip.open(path));idx=0;top=root(A,c)
    for p in rs:
        r=p+m*((1-p)*pow(m,-1,1814)%1814);lo=r
        while lo<=top:
            if generate:
                hi=min(top,lo<<24);attempts=0
                while True:
                    try:w=finder(A,c,M,r,lo,hi);break
                    except ValueError:
                        attempts+=1
                        if attempts>9:raise ValueError(('expense',c,t,lo.bit_length(),hi.bit_length()))
                        hi=root(lo*hi,2)
                book.append([hi,w]);
            else:hi,w=book[idx]
            assert lo<=hi<=top;verify(A,c,M,r,lo,hi,w);idx+=1
            lo=hi+1+(r-hi-1)%M
    assert idx==len(book)
    if generate:path.write_bytes(gzip.compress(json.dumps(book,separators=(',',':')).encode(),mtime=0))
    print('PASS multiplicity,depth,bands,bytes',c,t,idx,path.stat().st_size,flush=True)
if __name__=='__main__':
    sys.set_int_max_str_digits(0);run(int(sys.argv[1]),int(sys.argv[2]),'--discover' in sys.argv)
