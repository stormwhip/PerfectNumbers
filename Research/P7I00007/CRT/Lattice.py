"""Optional discovery only: python-flint. Discharge single (u,o,g,d,range,class) records."""
import sys,json,math
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here/'.scratch'),str(here)]
from flint import fmpz_mat
from Build import *

def witness(u,o,d,l,h,z):
    m=118*P**u; low=(l-z+m-1)//m; high=(h-z)//m
    if high-low<=1000:
        assert not any(A%(z+m*k)==0 for k in range(low,high+1));return ['trial']
    T=high; v=z*pow(m,-1,A)%A; n=d+4
    rows=[]
    for j in range(n):
        # f(k) = k+v vanishes mod actual r, so A f^j or k^(j-d)f^d vanishes mod r^d.
        e=min(j,d); shift=j-e; H=A if j<d else 1
        rows.append([H*math.comb(e,s-shift)*pow(v,e-s+shift,A)*T**s if shift<=s<=j else 0 for s in range(n)])
    # f^d uses reductions mod A allowed because r^d|A.
    mat=fmpz_mat(rows).lll(); pol=[]
    for row in mat.tolist():
        if sum(map(abs,row))>=l**d:continue
        c=[int(x)//T**k for k,x in enumerate(row)]
        # choose a small prime under which this exact polynomial has no root
        for p in (2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79):
            div=math.gcd(*c); cc=[w//div%p for w in c];
            if all(sum(a*pow(k,s,p) for s,a in enumerate(cc))%p for k in range(p)):
                return ['poly',c,p]
        pol.append(c)
    if len(pol)>=2:
        from flint import fmpz_poly
        f=fmpz_poly(pol[0]);
        for c in pol[1:]:f=f.gcd(fmpz_poly(c))
        if f.degree()==0:return ['gcd',pol]
    return None

def main():
    u=int(sys.argv[1]); o=13; groups={}
    for i in range(51,58-u):
        for _,g,d,l,h in scan(i,u)['gd']:
            if _==o:
                if d in groups:groups[d]=min(l,groups[d][0]),max(h,groups[d][1]);
                else:groups[d]=l,h
    path=here/f'Witness{u}.json'; data={}
    for d,(l,h) in groups.items():
        if h<118*P**u:continue
        for z in classes(o,u):
            left=l
            while left<=h:
                # Narrow multiplicative intervals; constant factor 10^4 normally enough for lattice bound.
                right=min(left*10000,h);w=witness(u,o,d,left,right,z)
                if not w: print('no witness',d,len(str(left)),len(str(right)),flush=True);break
                data[f'{d},{left},{right},{z}']=w;left=right+1
        path.write_text(json.dumps(data,separators=(',',':')));print(u,d,len(data),flush=True)
if __name__=='__main__':main()
