"""Independent integer-only checker; no imports from producers or certificates-as-premises."""
import json, math,sys
from pathlib import Path
here=Path(__file__).resolve().parent
P=4534166740403; X=7**18*P**58; B=10**2400; T=1657512883366138664291
A,rem=divmod((P**59-1)//(P-1),T); assert not rem
D=419**2*T**2*A

def rt(n,k):
    x=1<<((n.bit_length()+k-1)//k)
    while True:
        y=((k-1)*x+n//x**(k-1))//k
        if y>=x:break
        x=y
    assert x**k<=n<(x+1)**k
    return x

from functools import lru_cache
rt=lru_cache(maxsize=20000)(rt)
@lru_cache(None)
def roots(o,u):
    w=2
    while any(pow(w,(P-1)//f,P)==1 for f in [2,13,19,15913,576791]):w+=1
    zs=[]
    for j in range(1,o):
        z=pow(w,(P-1)//o*j,P);m=P
        for _ in range(1,u):
            err=(pow(z,o,m*P)-1)//m
            z+=m*(-err*pow(o*pow(z,o-1,P),-1,P)%P);m*=P
        z=1+118*((z-1)*pow(118,-1,m)%m);zs.append(z)
        assert pow(z,o,m)==1 and z%P!=1
    assert len(set(zs))==o-1
    return sorted(zs)

def count(a,b,z,m):
    s=a+(z-a)%m;return s,max(0,(b-s)//m+1)

def domain(i,u):
    q=2*P**i-1; M=B//(X*q); gap=B//(X*D*q); ov=(2*X*D*q*q*P**u)//(3*B); minrg=2*q*P**u//3
    out=[]; assert (10**7)**246>M
    for d in range(2,1+A.bit_length()//23):
        if (10**7+1)**d>A:break
        for o in (13,19):
            for g in range(o-1,1+M.bit_length()//23,2*o):
                if (10**7+1)**g>M:break
                a=max(10**7+1,rt(ov,min(d,g))+1,rt(minrg,g)+1);b=min(rt(A,d),rt(M,g))
                if g>d:b=min(b,rt(gap,g-d))
                if b>=a:out.append([o,g,d,a,b])
    return sorted(out)

def polycheck(u,d,l,h,z,w):
    m=118*P**u; H=(h-z)//m; typ=w[0];
    if typ=='trial':
        b,n=count(l,h,z,m);assert n<=1001 and all(A%v for v in range(b,h+1,m));return
    assert typ=='poly';c,p=w[1:];v=z*pow(m,-1,A)%A
    # Taylor coefficients at -v mod A through degree d-1; remaining (x+v)^d vanishes mod r^d.
    assert all(sum(c[j]*math.comb(j,k)*pow(-v,j-k,A) for j in range(k,len(c)))%A==0 for k in range(d))
    assert H>=0 and sum(abs(a)*H**j for j,a in enumerate(c))<l**d
    div=math.gcd(*c);assert div and p>=2 and all(sum(a//div*pow(k,j,p) for j,a in enumerate(c))%p for k in range(p))

@lru_cache(None)
def split(o,u,d,l,h):
    # Below A^(1/(d+1)) enumerate bases, above enumerate positive complementary integers.
    # Counts are for the superset ignoring primality; no reliance on factorization.
    m=118*P**u; cut=rt(A,d+1);checked=[0,0]; pending=[0,0]
    for z in roots(o,u):
        for j,(a,b,res) in enumerate([(l,min(h,cut),z),((A+h**d-1)//h**d,A//max(l,cut+1)**d,A*pow(z,-d,m)%m)]):
            if j==1 and h<=cut:continue
            s,n=count(a,b,res,m)
            if n>2000:pending[j]+=n;continue
            for x in range(s,b+1,m):
                if A%x==0:
                    if j==0:assert A%x**d
                    else:
                        r=rt(A//x,d);assert r**d!=A//x or not(l<=r<=h and r%m==z)
            checked[j]+=n
    return checked,pending

def main():
    cert=json.loads((here/'Certificate.json').read_text()); witnesses=json.loads((here/'Witness5.json').read_text()); polys={}
    for key,w in witnesses.items():
        d,l,h,z=map(int,key.split(','));assert z in roots(13,5);polycheck(5,d,l,h,z,w);polys.setdefault((d,z),[]).append((l,h))
    assert P-1==2*13*19*15913*576791
    assert all(not any(t%v==0 for v in range(2,math.isqrt(t)+1)) for t in (2,13,19,15913,576791))
    assert all(A%k for k in range(119,10**7+1,118));assert math.gcd(P*118,A)==1
    lo,hi,labels=cert['uniform']; assert lo==10**7+1 and hi==rt(A,9) and (hi+1)**4>B//(X*D*(2*P**51-1))
    q=2*P**51-1; ov=2*X*D*q*q*P**6//(3*B); msize=B//(X*q)
    # Separate deliberately weaker ORIGINAL D test for d<=8 per request, strength not needed for closure.
    oldov=2*X*(D//(419*T))*q*q*P**6//(3*B)
    oldupper=rt(msize,12); assert oldupper**5<=oldov and oldupper**6>oldov
    assert all(rt(ov,d)+1>rt(msize,12) for d in range(1,6))
    for o,n,hits in labels:
        m=118*P**6; vs=[r for z in roots(o,6) for r in range(lo+(z-lo)%m,hi+1,m)];assert n==len(vs) and hits==[r for r in vs if A%r==0]==[]
    assert labels==[[13,191,[]],[19,279,[]]]
    assert [(t['i'],t['u']) for t in cert['cases']]==[(i,u) for i in range(51,57) for u in range(1,58-i)]
    summary=[]
    for t in cert['cases']:
        i,u=t['i'],t['u'];m=118*P**u;rows=domain(i,u);assert rows==sorted(t['gd']); actual=[]
        for o in (13,19):
            intervals=[]
            for l,h in sorted((l,h) for oo,g,d,l,h in rows if oo==o):
                if intervals and l<=intervals[-1][1]+1:intervals[-1][1]=max(h,intervals[-1][1]);
                else:intervals.append([l,h])
            for l,h in intervals:
                starts=[count(l,h,z,m) for z in roots(o,u)];n=sum(v for s,v in starts)
                hits=None if n>cert['cap'] else [r for s,v in starts for r in range(s,h+1,m) if A%r==0];assert not hits;actual.append([o,l,h,n,hits])
        assert actual==t['union']; unknown=[];met=[0,0]; lattice=0
        for o,g,d,l,h in rows:
            ch,pen=split(o,u,d,l,h);met=[x+y for x,y in zip(met,ch)]
            if not any(pen):continue
            if any(oo==o and left<=l and h<=right and hits==[] for oo,left,right,n,hits in actual):continue
            if u==5 and o==13:
                for z in roots(o,u):
                    cursor=l
                    for a,b in sorted(polys.get((d,z),[])):
                        if cursor>=a and cursor<=b:cursor=b+1
                    if cursor<=h:break
                else:lattice+=1;continue
            unknown.append([o,g,d])
        summary.append(dict(i=i,u=u,covers=len(rows),base_checks=met[0],cofactor_checks=met[1],lattice_rows=lattice,open_gd=unknown)); print(i,u,'open',len(unknown),'lattice',lattice,'checks',met)
    if '--save' in sys.argv:(here/'Summary.json').write_text(json.dumps(summary,separators=(',',':'))+'\n')
    else:assert summary==json.loads((here/'Summary.json').read_text())
    assert [(s['i'],s['u']) for s in summary if not s['open_gd']]==[(51,5),(51,6),(52,5)]
if __name__=='__main__':main()
