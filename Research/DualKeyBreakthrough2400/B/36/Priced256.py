"""Discount exact ordinary and high-Euler supply while saving D^(1/f) via weighted internal losses; no assumption on squarefreeness."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *

def main(f=10):
    E=price2(rows,p)[1]; lim=20000;al=[]
    # For each (o,j,c) class over budget, bound its fractional loss even without testing divisibility, but cap the product: filtered candidates divide D jointly.
    for c in (1,2):
        df=f*(2 if c==1 else 1)
        for o in divisors(p-1):
            if o<2 or o%4==0:continue
            h=5 if o==2 else o-1
            # stop at each depth as soon as all legal candidates lie above hi0
            hi0=root(D//R0,c)
            if R0**(h*(df-1))>=p**(255*2*df):continue
            for j,m,rr in root_levels(p,o,255):
                per=514*m
                lr=[(r+m*((1-r)*pow(m,-1,514)%514)) for r in rr];lr=[R0+(x-R0)%per for x in lr];
                if min(lr)>hi0:break
                if all(x**(h*(df-1))>=m**(2*df) for x in lr):continue
                a=2*df;b=h*(df-1);g=gcd(a,b);hi=min(hi0,root(m**(a//g)-1,b//g));
                for lo in lr:
                    if lo>hi:continue
                    k=(D+hi**c-1)//hi**c;hiK=D//lo**c;rr0=D*pow(lo,-c,per)%per; k=max(k,R0);k+=(rr0-k)%per
                    n=(hi-lo)//per+1;nk=max(0,(hiK-k)//per+1)
                    if min(n,nk)>lim:al.append((c,o,j,len(str(min(n,nk))),len(str(lo)),len(str(hi))));continue
                    if n<=nk:
                        for z in range(lo,hi+1,per):assert D%z**c
                    else:
                        for u in range(k,hiK+1,per):
                            if D%u==0:
                                z=root(D//u,c);assert z**c*u!=D or z%per!=lo%per or z<lo or z>hi
    print('f',f,'unverified',len(al),al[:30],flush=True);print('worst remaining',sorted(al,key=lambda t:t[3])[-5:],flush=True)
    if not al:print('floor',floor10((X*p**510/prod(E.values(),start=F(1)))*root(D,f)),flush=True)
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);main(int(sys.argv[1]))
