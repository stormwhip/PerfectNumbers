"""Cold, fail-closed: 3|N on h30 remaining small windows i=20,21,22. No discovery import."""
import sys,json
from pathlib import Path
from math import gcd,prod
from functools import cache
from fractions import Fraction
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent));import CheckForest as CF
from CheckWindows import main as check_windows
P=4534166740403;B=10**2400;A=17878280079193;Y=419;X=7**18*P**30
@cache
def sig(z,e):return (z**(e+1)-1)//(z-1)
D=419*sig(P,30);Z=D//(Y*A)

def verify():
    assert __debug__;check_windows();row=CF.packet(H.parent/'Windows.json')['30'];loss=Fraction(row['U_numerator'],row['U_denominator']);assert CF.order_costs()(29)==loss;assert all(row['windows'][str(i)]==[1] for i in range(20,23));assert gcd(X,D)==gcd(Z,A*Y)==1 and sig(7,18)==Y*P and D==Z*A*Y
    p=CF.packet(H/'SmallWindows2298.json');check=cache(lambda z:prime(z))
    def prime(n):
        if n<2**64:assert CF.mr64(n);return
        if (c:=p['ecpp'].get(str(n))) is not None:
            for rr in c:n=CF.elliptic(n,rr)
            assert CF.mr64(n);return
        F=1;qs=set()
        for q,e,a in p['pock'][str(n)]:
            assert 1<q<n and q not in qs and type(e)==int and e>0;qs.add(q);check(q);F*=q**e;assert pow(a,n-1,n)==1 and gcd(n,pow(a,(n-1)//q,n)-1)==1
        assert (n-1)%F==0 and F*F>n
    assert all(CF.mr64(z) for z in [3,7,19,Y,A,P]);allv={3,Y,A};kept={3,Y,A};ch={}
    for y,z in p['edges']:
        assert z in allv and y not in allv and D%y;allv.add(y);check(y);assert y not in (2,7,P,19) and pow(y,247,P)!=1 and (y<2*P**20-1 or y%P!=P-1)
        if z in kept and y!=5:kept.add(y);ch.setdefault(z,[]).append(y)
    assert all(pow(z,247,P)!=1 for z in (3,Y,A)); pool=X*D*prod(kept);outside=D//(A*Y)
    for i in [20,21,22]:
        m=P**i;Q=2*m-1;t=29-i
        def join(u,v):return min(B+1,u[0]*v[0]),min(B+1,u[1]*v[0],u[0]*v[1]),min(B+1,u[2]*v[2])
        @cache
        def price(z):
            ret=[B+1]*3;j=2
            while z**j<max(ret):
                w=z**j;s=sig(z,j)
                if gcd(s,95)==1 and s%7**19:
                    a=s
                    while (g:=gcd(a,pool))>1:a//=g
                    # q|a implies residual r=a/q is -a mod m and a mod 4.
                    r=a%4;r+=4*((-a-r)*pow(4,-1,m)%m);r=r or 4*m
                    v=(w*a,w*a if Q*r>a else w,w)
                    for c in ch.get(z,()):
                        if s%c==0:v=join(v,price(c))
                    ret=list(map(min,ret,v))
                j+=2
            return tuple(ret)
        # Joint net/pure minima need not occur at the same root exponents. Test axes EXACTLY.
        ncap=B//(X*Q*outside);pcap=B*loss.numerator//(X*Q*P**(12*t)*loss.denominator)
        def axis(z):
            j=2;out=[]
            while z**j<=min(ncap,pcap):
                w=z**j;s=sig(z,j)
                if gcd(s,95)==1 and s%7**19:
                    a=s
                    while (g:=gcd(a,pool))>1:a//=g
                    r=a%4;r+=4*((-a-r)*pow(4,-1,m)%m);r=r or 4*m
                    v=(w*a,w*a if Q*r>a else w,w)
                    for c in ch.get(z,()):
                        if s%c==0:v=join(v,price(c))
                    if v[1]<=ncap and v[2]<=pcap:out.append((j,v))
                j+=2
            return out
        ss=price(3);a1=axis(A);a2=axis(Y);tested=0
        for e,u in a1:
            for f,v in a2:
                if sig(7,18)*sig(P,30)*sig(A,e)*sig(Y,f)%7**19==0:continue
                tested+=1;st=join(ss,join(u,v));assert st[1]>ncap or st[2]>pcap,('unclosed',i,e,f)
        price.cache_clear();print('h30 | 3-support | i=',i,'EXCLUDED; admissible candidates checked:',tested,flush=True)
if __name__=='__main__':verify()
