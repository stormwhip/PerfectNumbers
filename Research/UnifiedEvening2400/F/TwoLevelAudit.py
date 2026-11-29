"""Independent reconstruction/check of two-level ownership, one-parent refund and residual 720 window."""
from math import gcd,isqrt,prod
from itertools import accumulate
from collections import Counter
B=10**2400;X=3**856;W=3*X;A=(W-1)//2;R=2+1714*3000000000;L=30000;K=L**2;ban=prod((7,11,13,19,31));assert __debug__
sv=bytearray(b'\1')*250001;sv[:2]=bytes(2)
for j in range(2,501):
    if sv[j]:sv[j*j::j]=bytes(len(sv[j*j::j]))
allp=[p for p,z in enumerate(sv) if z];P=[p for p in allp if p<=L];sg=lambda t:t*t+t+1;fg=lambda t:gcd(sg(t),ban)>1

def prime64(n):
    if n<=2:return n==2
    if not n%2:return False
    assert n<2**64;d=n-1;s=0
    while d%2==0:s+=1;d//=2
    return all(a%n==0 or pow(a,d,n)==1 or any(pow(a,d*2**k,n)==n-1 for k in range(s)) for a in (2,325,9375,28178,450775,9780504,1795265022))

def kids(t):
    z=sg(t)//3;ls=set()
    for p in P:
        if p*p>z:break
        if z%p==0:ls.add(p)
        while z%p==0:z//=p
    if z>1 and z<3000000**2 and prime64(z):ls.add(z)
    assert all(prime64(a) and sg(t)%a==0 for a in ls)
    return ls

used=set();tar=[];owners={};two=0;deb=[]
for p in P:
    if p%3!=1 or ban%p==0 or fg(p):continue
    # named valid parent itself is not allowed to be an auxiliary of an earlier source.
    assert p not in used
    v=1; fam=[]
    for t in sorted(kids(p),key=lambda t:(fg(t),t),reverse=True):
        if t%3!=1 or t in used or A%t==0 or p*p*v>=K:continue
        cs=[]
        if fg(t):fee=t**4
        elif t>L:
            c=1
            if p*p*v*t*t<K*K:
                for a in sorted(kids(t),key=lambda a:(fg(a),a),reverse=True):
                    if a%3!=1 or a==t or A%a==0 or a in used:continue
                    b=a**4 if fg(a) else a*a//K if a>L else 0
                    if b<=1:continue
                    c*=b;cs.append(a)
                    if c>=K or p*p*v*t*t*c>=K*K:break
            fee=min(t*t,t*t*c//K)
        else:continue
        if fee>1:
            family=[t,*cs];assert not (set(family)&used);used.update(family);fam+=family;v*=fee;two+=bool(cs)
    if fam:owners[p]=fam
    if p*p<K:
        h=min(p*p*v,K);tar.append(h)
        if fam:deb.append((h,p*p))
    u=3
    while p**(2*u)<K:
        if gcd((p**(3*u)-1)//(p-1),ban)>1:break
        tar.append(p**(2*u));u*=3
assert len(owners)==653 and two==29 and not set(owners)&used
cs=lambda vals:[1,*accumulate(sorted(vals+[K]*176)[:176],int.__mul__)];M=cs(tar);O=M.copy()
for p,p2 in deb:
    tt=tar[:];tt.remove(p);tt.append(p2);O=list(map(min,O,cs(tt)))

def tests(s,m):
    y=3**s;q=2*m*y-1;k=856-s;den=max(q,W)*(W//y+4);outer=False;inner=False
    for i in range(k+1):
        u=X*q*M[k-i];z=R**(2*i)
        outer|=2*X*q*q*O[k-i]*max(A*R,z)<=3*B
        inner|=u*max(A*R,z)<=B and 2*u*q*z<=3*B and u*q*y*max(A,z)<=B*den
    return inner,outer
li=[];lo=[]
for s in range(680,857):
    y=3**s;m=next(n for n in range(1,10000,2) if gcd(n,3*ban)==1 and all((2*y*n-1)%p for p in P if p<=599));ine,oute=tests(s,m)
    if ine:li.append(s)
    if oute:lo.append(s)
assert li==list(range(720,857)) and lo==list(range(731,857))
assert tests(720,8185)[0] and not tests(720,8186)[0]
s=720;Y=3**s;room=B//(X*M[856-s]);cnt=Counter()
for m in range(1,8186,2):
    if gcd(m,3*ban)!=1 or any((2*(Y%p)*m-1)%p==0 for p in allp if p>=5):continue
    q=2*Y*m-1;cap=room//q;orders=[o for o in range(5,101,2) if o%3 and (q-1)%o==0 and R**(o-1)<=cap];assert R**100>cap
    if not orders:cnt['no-order']+=1;continue
    if pow(2,q-1,q)!=1:cnt['Fermat']+=1;continue
    cnt['roots']+=1
    for o in orders:
        assert q**(o-1)>cap
        g=next(x for a in range(3,1024) if pow((x:=pow(a,(q-1)//o,q)),o,q)==1 and all(pow(x,j,q)!=1 for j in range(1,o) if o%j==0))
        for j in range(1,o):
            if gcd(j,o)!=1:continue
            r=pow(g,j,q);assert r<R or r**(o-1)>cap or r%1714!=1 or A%r
assert cnt=={'no-order':94,'Fermat':138,'roots':4};print('PASS validated ownership',len(owners),'second level',two,'s=720 m<=8185',cnt,'external s>=731, internal s>=721')
