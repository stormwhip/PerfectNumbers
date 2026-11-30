"""Evaluate all monotone emitter alternatives by direct integer roots, then exact CRT with no unscanned tail rejection."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Reserve256 import *
from Emitters import inside_euler

def solve(f,h,premium=0):
    P=1093 if h==256 else 398581
    rr=((3,6),(P,h)) if h==256 else ((3,6),(1093,2),(P,h));fix,odd,X,S,D,_=get_context(rr);V,E=price2(rr,P);a,b=V.numerator,V.denominator;nz=(h if h==256 else h);W=P**(h+1);Rp=R0;A=prod(BAN);rem={}
    for j in range(198 if h==256 else h):
        y=P**j;u=y*y;den=b*B*u
        # Uniform tax only when the least representative already exceeds T; never apply it to a deleted emitter row's price.
        tax=10**premium if 2*y-1>10**6 else 1
        internal=root((den**f)//((a*tax)**f*D),f-1)
        external=root((den**f)//((a*tax)**f*D),f)
        if premium and tax==1:
            # Piecewise upper envelope: below or equal to threshold use untaxed bound, above threshold use taxed bound.
            internal=max(min(internal,10**6),root((den**f)//((a*10**premium)**f*D),f-1))
            external=max(min(external,10**6),root((den**f)//((a*10**premium)**f*D),f))
        ex0=isqrt(3*B//(2*X*D*Rp)); z1=root(((9*b*B**2*u)**f)//((4*a*X)**f*Rp),4*f)
        z2=root(((9*b*B**2*u)**f)//((4*a*X*D*Rp)**f*D),4*f)
        # score q^2/max(W,q), use integer threshold on each side
        F=B*(W//y+4);L=X*D*y;z0=max(min(W,isqrt(F*W//L)),F//L if F>=W*L else 0)
        ext=min(external,max(min(ex0,z2),min(z0,z1)))
        internal=min(internal,D)
        for i0 in (range(1) if h==256 else range(2)):
            for d3 in range(7 if h==256 else 6):
                m=y*(1093**i0)*3**d3;lo=2*m-1;mod=4*m
                if lo>max(internal,ext):continue
                hasIn=(lo<=internal and inside_euler(lo,m,D));ceiling=max(ext,internal if hasIn else 0)
                for k in range(1,1601,2):
                    q=2*k*m-1
                    if q>ceiling:break
                    if q>ext and (not hasIn or D%q):continue
                    if q<5 or gcd(k,3*1093*P*A)!=1 or any(q!=t and q%t==0 for t in SMALL):continue
                    if q.bit_length()<320 and pow(2,q-1,q)!=1:continue
                    rem.setdefault(j,[]).append((i0,d3));break
                else:rem.setdefault(j,[]).append((i0,d3))
    print('linear',h,f,'depths',len(rem),'range',min(rem),max(rem),'cells',sum(map(len,rem.values())),flush=True);return rem
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);h,f=map(int,sys.argv[1:3]);K=18 if '--premium' in sys.argv else 0;path=H/(f'Linear-{h}-{f}'+('-K18' if K else '')+'.json');v=json.loads(json.dumps(solve(f,h,K))); 
if __name__=='__main__':
    if '--record' in sys.argv:path.write_text(json.dumps(v,separators=(',',':'))+'\n',encoding='utf8')
    else:assert v==json.loads(path.read_bytes())
