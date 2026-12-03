"""Audit B's internal-position cones, no imports of its CRT/interval setup or lattice verifier."""
from pathlib import Path
from math import gcd,isqrt,comb
import gzip,json
H=Path(__file__).resolve().parent;G=H.parent/'LinearWide/Paired/Positions'

def check(key,i,j,tables,K=None):
    assert key in ('A','C') and 0<=i<=268 and 0<=j<=101 and i+j
    base,ell,rm=(31,269,3229) if key=='A' else (3229,103,1);n,rem=divmod((base**ell-1)//(base-1),rm)
    assert not rem and n%ell and gcd(n,base-1)==1 and all(ell%k for k in range(2,isqrt(ell)+1))
    m=31**i*3229**j;s=m*4*ell;assert gcd(s,n)==1
    # First impose -1 mod m, then lift to 1 mod 4ell (opposite convention to B).
    r=(m*(2*pow(m,-1,4*ell)%(4*ell))-1)%s;assert r%m==m-1 and r%(4*ell)==1
    assert len(tables)==2;counts=[0,0,0]
    lows=[2,1];tops=[isqrt(n),n//(isqrt(n)+1)]
    if K is not None:
        import sys;sys.path.insert(0,str(H));from RefundGrid import X,D,Y,H as RHS
        assert type(K) is int and 75<=K<=300;cost=X**40*D**5*(Y//m)**78*10**(40*K);target=RHS//cost
        low=0;high=1<<((target.bit_length()+34)//35)
        while high-low>1:
            mid=(high+low)//2
            if mid**35<=target:low=mid
            else:high=mid
        top=min(n,low);lower=max(5*10**12,2*m-1);assert low**35<=target<(low+1)**35
        lows=[lower,(n+top-1)//top if top else n+1];tops=[min(top,isqrt(n)),n//max(lower,isqrt(n)+1)]
    for claims,res,minv,maxv in zip(tables,[r,n*pow(r,-1,s)%s],lows,tops):
        start=(minv-res+s-1)//s;end=(maxv-res)//s;assert start>=0
        for hi,w in claims:
            lo=start;assert lo<=hi<=end;start=hi+1;counts[0]+=1
            if w=='direct':assert hi-lo<16 and all(n%(res+s*k) for k in range(lo,hi+1));continue
            dim,u,polys=w;assert 1<=u<dim<=64 and polys
            mid=(lo+hi)//2;c=(res*pow(s,-1,n)+mid)%n
            for poly in polys:
                assert len(poly)==dim and 0<sum(abs(a)*max(1,mid-lo,hi-mid)**k for k,a in enumerate(poly))<(res+s*lo)**u
                # Row j evaluates at W=k-mid as n^(u-j)(W+c)^j or W^(j-u)(W+c)^u.
                # Every row is divisible by the genuine divisor^u at a possible integer root.
                residual=list(poly)
                for k in reversed(range(dim)):
                    d=min(k,u);b=n**(u-d);mult,rest=divmod(residual[k],b);assert rest==0
                    for t in range(d+1):residual[t+k-d]-=mult*b*comb(d,t)*c**(d-t)
                assert not any(residual)
            # Independent exact common-integer-root obstruction (no factoring of n).
            if any(all(any(sum(a*pow(v,t,p) for t,a in enumerate(poly))%p for poly in polys) for v in range(p)) for p in (2,3,5,7,11,13,17,19,23,29,31)):
                counts[1]+=1;continue
            # For polynomials with common modular roots, the audited stock common-root primitive checks all actual integer roots.
            import runpy
            V=runpy.run_path(str(H.parents[1]/'CHGN2400/Verify.py'));g=[]
            for poly in polys:g=V['polygcd'](g,poly)
            for root in V['integer_roots'](g,lo-mid,hi-mid):assert n%(res+s*(mid+root))
            counts[2]+=1
        assert start==max(end+1,(minv-res+s-1)//s)
    return counts

def main():
    files=sorted(G.glob('*.json.gz'));assert files
    for p in files:
        key,i,j,rows=json.loads(gzip.decompress(p.read_bytes()));assert p.name==f'{key}-{i:03d}-{j:03d}.json.gz';print(key,i,j,check(key,i,j,rows),flush=True)
if __name__=='__main__':main()
