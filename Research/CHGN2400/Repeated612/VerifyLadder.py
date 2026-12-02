"""Cold multiplicity m CHGN verification for Phi_613(13)."""
import gzip
import json
from math import comb, gcd, isqrt
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from Verify import (ceildiv, integer, in_lattice, integer_residues, integer_roots,
                    require, verify_class, window_parameters)

P, E, L = 13, 612, 613
X = P ** E
A = (P * X - 1) // 12
M = 2 * L


def progression(b):
    require(type(b) is int and 1 <= b <= E, 'invalid depth')
    require(all(L % d for d in range(2, isqrt(L)+1)) and P % L != 1,
            'not a prime cyclotomic index or order-one exception')
    pp = P**b
    s = M*pp
    roots = sorted(x+pp*((1-x)*pow(pp,-1,M)%M) for x in integer_residues(P,b))
    require(gcd(A,s) == 1 and all(gcd(x,s) == 1 for x in roots),'nonunit class')
    return s,roots


def rows(c,h,u,m):
    require(type(h) is int and type(u) is int and 1 <= u and m*u < h <= 64,
            'invalid multiplicity lattice parameters')
    result=[]
    for j in range(h):
        k=min(j,m*u)
        result.append([0]*(j-k)+[A**(u-k//m)*comb(k,l)*c**(k-l) for l in range(k+1)])
    return result


def window(s,r,lo,hi,proof,m):
    if proof == 'direct':
        require(hi-lo < 16,'oversized direct window')
        return not any(A%(s*x+r)**m==0 for x in range(lo,hi+1))
    require(isinstance(proof,list) and len(proof)==3,'invalid window')
    h,u,a=proof
    mid,W,D,c=window_parameters(A,s,r,lo,hi)
    in_lattice(rows(c,h,u,m),a)
    require(0 < sum(abs(v)*W**i for i,v in enumerate(a)) < D**(m*u), 'strict norm failed')
    return not any(A%(s*(mid+w)+r)**m==0 for w in integer_roots(a,lo-mid,hi-mid))


def verify_record(r):
    b,m=r['depth'],r['multiplicity']
    require(type(m) is int and 1 <= m <= 4,'unsupported multiplicity')
    s,roots=progression(b)
    classes=r['classes']
    require(isinstance(classes,list) and len(classes)==len(roots),'missing class')
    count=0
    for a,claims in zip(roots,classes):
        if m==1:
            require(not verify_class(A,s,a,claims),'unexpected simple divisor')
            count+=sum(map(len,claims))
            continue
        upper=first_root(A,m)
        start,end=ceildiv(2-a,s),(upper-a)//s
        lo=start
        require(isinstance(claims,list),'invalid class')
        for row in claims:
            require(isinstance(row,list) and len(row)==2,'bad row')
            hi,proof=row
            require(lo <= integer(hi) <= end,'invalid endpoint or overlap')
            require(window(s,a,lo,hi,proof,m),'genuine repeated divisor')
            lo=hi+1
            count+=1
        require(lo==max(start,end+1),'coverage gap')
    return m,b,count


def first_root(n,m):
    if m==2:return isqrt(n)
    lo,hi=0,1<<ceildiv(n.bit_length(),m)
    while lo+1<hi:
        mid=(lo+hi)//2
        if mid**m <= n:lo=mid
        else:hi=mid
    require(lo**m <= n < (lo+1)**m,'invalid integer root')
    return lo


def load(path):
    with gzip.open(path,'rt',encoding='ascii') as f:
        doc=json.load(f)
    require(doc['version']==1 and doc['records'],'unexpected archive')
    return doc['records']


def main():
    sys.set_int_max_str_digits(0)
    require(len(sys.argv) <= 2,'usage: VerifyLadder.py [receipt]')
    records=load(Path(sys.argv[1]) if len(sys.argv)==2 else HERE/'Certificate.json.gz')
    seen=set()
    for r in records:
        m,b,count=verify_record(r)
        require(m not in seen,'duplicate multiplicity')
        seen.add(m)
        print(f'PASS (13,612): r^{m}|A implies depth <= {b-1}; {count} windows',flush=True)
    if len(sys.argv)==1:
        bounds={r['multiplicity']:r['depth'] for r in records}
        require(bounds=={1:164,2:90,3:64,4:52},'bundled coverage or cutoff mismatch')


if __name__=='__main__':main()
