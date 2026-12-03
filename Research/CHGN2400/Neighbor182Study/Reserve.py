"""Exact reserve-cap comparison only; no whole-cell claims."""
from math import gcd,isqrt
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'NeighborScreen'))
from Screen import A,R,scan


def windows(h,w,f,ctx):
    st,ar,_,blocks,H,U,premium,_=ctx
    B=10**2400; g=h-A.V._vp(ar.sigma,23)[0]
    e=R.measure(23,g,B//ar.x,H,ar.d,blocks,dict(st.exact),w,f,fixed=True)
    rb,o=e['rebate'],e['exterior_rebate']
    K=H**f*ar.d**(f-1)*rb.numerator*o.numerator**f//(rb.denominator*o.denominator**f)
    m=23**g; weight=23**(w*f)
    total=0;first=None;last=None;wide=0
    for j in range(g,-1,-1):
        if not K:break
        M,d=4*m,2*m-1;low=max(5,d)
        cap=min(H//premium,H//(m//gcd(m,U)),(isqrt(1+8*H*U)-1)//2,R.iroot(K,f))
        _,n=R._progression(low,cap,d,M)
        if n:
            if first is None:first=j
            last=j;total+=n
        hi=min(ar.d,R.iroot(K,f-1),2*H*U-1)
        wide+=int(hi>=low)
        K//=weight;m//=23
    return total,first,last,wide,e['euler_min'],e


def main():
    for h in map(int,sys.argv[1:] or ['182','174']):
        ctx=scan(h,context=True)
        for w,f in ((9,9),(10,9),(11,9),(12,9),(9,8),(9,10),(9,12),(9,16),
                    (8,8),(10,8),(11,8),(12,8),(8,10),(10,10),(11,10),(12,10),
                    (7,7),(8,7),(9,7),(10,7),(11,7),(12,7)):
            try:print(h,w,f,windows(h,w,f,ctx)[:-1],flush=True)
            except R.NotProved as e:print(h,w,f,str(e),flush=True)


if __name__=='__main__':main()
