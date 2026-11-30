"""Reserve compulsory 1093^256 output while pricing all nonfixed high rows."""
from pathlib import Path
from math import gcd,isqrt
import sys,json
H=Path(__file__).resolve().parent;R=H.parents[2];sys.path.insert(0,str(R/'AstraFinalAfternoon2400/Three'))
from CleanPrice import *
p=1093;rows=((3,6),(p,256));fixed,odd,X,S,D,_=get_context(rows);R0=10**7+1
@cache
def root(n,k):
    if n<2:return n
    if k>30 and n.bit_length()<20000:
        lo=0;hi=1<<((n.bit_length()+k-1)//k)
        while hi-lo>1:
            mid=(hi+lo)//2
            if mid**k<=n:lo=mid
            else:hi=mid
        return lo
    # Tight certified upper start: top 63 bits of the result; avoids k slow initial Newton steps. No floating-point proof.
    shift=max(0,(n.bit_length()-1)//k-62);small=n>>(shift*k);lo=0;hi=1<<((small.bit_length()+k-1)//k)
    while hi-lo>1:
        mid=(hi+lo)//2
        if mid**k<=small:lo=mid
        else:hi=mid
    x=hi<<shift
    while True:
        z=((k-1)*x+n//x**(k-1))//k
        if z>=x:return x
        x=z

def run(f,cap):
    assert D==sig(p,256) and gcd(2*257*p*(p-1),D)==1 and pow(2,D-1,D)!=1 and all(D%v for v in range(515,R0,514)) and all(root(D,k)**k!=D for k in range(2,120) if R0**k<=D)
    V,E=price2(rows,p);cnt=0;worst=0;todo=[]
    # x^c|D, c>=1: c=1 ordinary h>=2 reserves at most h/(2f), all others reserve h/f.
    # Euler h>=5 may also have c=1, still c<=h/2 because high. f>=2, order 2 costs five exponent units.
    maxlen=(B//X).bit_length()+1;assert 5**(p**2-1)>B and 5**((p-1)*(f-1))>=p**(2*f)
    for c in (1,2):
        d=2 if c==1 else 1;d*=f
        for o in divisors(p-1):
            if o==1 or not o%4 or o>maxlen:continue
            h=5 if o==2 else o-1
            if R0**(h*(d-1))>=p**(255*2*d):continue
            # When order two runs over a legal high Euler power, the five-unit baseline and length shift are disjoint.
            assert 5**((o*(p-1)-(4 if o==2 else 0))*(d-1))>=p**(2*d)
            hi0=root(D//R0,c)
            for j,m,rr in root_levels(p,o,255):
                power=h*(d-1);a=2*d;g=gcd(a,power);a//=g;power//=g
                hi=min(hi0,root(m**a-1,power));period=514*m
                if hi<R0:continue
                for r in rr:
                    x=r+m*((1-r)*pow(m,-1,514)%514);lo=R0+(x-R0)%period
                    if lo>hi:continue
                    lowk=(D+hi**c-1)//hi**c;highk=D//lo**c;y=D*pow(pow(x,c,period),-1,period)%period;lowk=max(R0,lowk);lowk+=(y-lowk)%period
                    n=(hi-lo)//period+1;k=max(0,(highk-lowk)//period+1);worst=max(worst,min(n,k));
                    if min(n,k)>cap:todo.append((c,o,j,min(n,k)));continue
                    cnt+=min(n,k)
                    if n<=k:
                        for t in range(lo,hi+1,period):assert D%t**c
                    else:
                        for z in range(lowk,highk+1,period):
                            if D%z==0:
                                t=root(D//z,c);assert t**c*z!=D or t%period!=x or not lo<=t<=hi
    print('f',f,'tested',cnt,'worst',worst,'unresolved',len(todo),'first',todo[:2],flush=True)
    if todo:return
    bound=V**f*D;print('global high floor',floor10(F(root(bound.numerator//bound.denominator,f))), 'ratio>B',bound>B**f,flush=True)
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);run(int(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 50000)
