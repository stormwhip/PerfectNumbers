"""Exact h182 exterior completion threshold and h174 affine obstruction notes."""
from math import gcd,isqrt
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'NeighborScreen'))
from Screen import R,scan


def threshold(h):
    st,ar,e,blocks,H,U,premium,_=scan(h,context=True)
    w=f=9;p=23;g=e['g'];m=p**g
    rb,o=e['rebate'],e['exterior_rebate']
    K=H**f*ar.d**(f-1)*rb.numerator*o.numerator**f//(rb.denominator*o.denominator**f)
    rows=[]
    for j in range(g,-1,-1):
        if not K:break
        low=max(5,2*m-1);M=4*m;r=2*m-1
        independent=min(H//(m//gcd(U,m)),(isqrt(1+8*H*U)-1)//2,R.iroot(K,f))
        first,count=R._progression(low,min(independent,H//premium),r,M)
        if count:rows.append((j,count,first,H//(first*premium)+1))
        m//=p;K//=p**(w*f)
    return premium,rows


if __name__=='__main__':
    for h in map(int,sys.argv[1:] or ['182','180','174']):
        premium,rows=threshold(h)
        print(h,'premium bits',premium.bit_length(),'raw exterior',sum(row[1] for row in rows),
              'min integer additional multiplier',max((row[3] for row in rows),default=1),
              'constraining depth',max(rows,key=lambda row:row[3])[0] if rows else None)
        print('depths',[(d,n) for d,n,_,_ in rows])
