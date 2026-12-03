"""Independent sparse internal S-axis CRT, integer price thresholds and prime-power root lift."""
from math import isqrt,gcd
from functools import cache
P,S=31,3229;X=P**268*S**102;Y=X//S;A=(P**269-1)//30//S;C=(S**103-1)//3228;R=10**11+1;B=10**2400
@cache
def roots(p,j,c,target):
    # Solve u^c=target mod p^j via quadratic Newton lifting of all mod-p roots.
    v=[u for u in range(1,p) if pow(u,c,p)==target%p];m=p;lim=p**j
    while m<lim:
        m=min(lim,m*m)
        v=[(u-(pow(u,c,m)-target)*pow(c*pow(u,c-1,m),-1,m))%m for u in v]
    assert len(v)==len(set(v)) and all((pow(u,c,lim)-target)%lim==0 for u in v)
    return v

def crt(x,a,y,b):return y+b*((x-y)*pow(b,-1,a)%a)

def check():
    H=B**40*2**594;tot=0;shapes=0
    for n,w,ell,jmax in ((A,C,269,29),(C,A,103,27)):
        base=X**40*n**40*w**5*10**1680
        for j in range(1,jmax+1):
            m=S**j
            # rearranged price; no binary search or assumption about increasing cost in a.
            cut=(base*(Y//m)**78+H-1)//H
            av=[a for a in range(269) if cut<=P**(78*a-40*max(0,a-3))];
            if not av:continue
            a=min(av);pp=P**(a-1);assert a>=4 and n<10**1000 and X*R**150>B
            lb=max(R,P**(a-3));s=m*pp*2*ell;assert s>isqrt(n)
            # primitive odd orders exactly 3,5,15; union = nontrivial 15th roots mod P^t.
            proots=[u for u in roots(P,a-1,15,1) if u%P!=1];assert len(proots)==14
            for c in range(1,150,2):
                if lb**c*(2*m-1)>n:continue
                assert pow(-n,807,S)!=1 and (n%4==3 or pow(-n,1614,S)==S-1)
                shapes+=1
                for v in roots(S,j,c,(-n)%m):
                    for u in proots:
                        x=crt(crt(u,pp,v,m),pp*m,1,2*ell);assert x%pp==u and x%m==v and x%(2*ell)==1
                        partner=n*pow(x,-1,s)%s
                        cand=[x] + ([n//partner] if partner and n%partner==0 and partner<=isqrt(n) else [])
                        assert not any(r>=lb and n%r**c==0 and (n//r**c+1)%m==0 and n//r**c>=2*m-1 for r in cand)
                        tot+=1
    assert (shapes,tot)==(57,826);print('PASS 57 S-axis shapes / 826 classes, independent power roots, thresholds and reciprocal CRT.')
if __name__=='__main__':check()
