"""No ordinary zero-supply emitter at s>=116 in the remaining 7:906, 3-present lane."""
from FifthCheck import A,H,prime,sig,factor
from math import prod
from fractions import Fraction as F
import json

def main(depth,limit):
    cap=10**111*7**limit
    tree=json.loads((H/'linout115from3.json').read_bytes()); labels={3};cnt=[0,0,0]
    def walk(n,rows,free):
        c=prod(factor(p,h) for p,h in rows.items())*prod(factor(p,2) for p in free);cnt[0]+=1
        if n is True:
            ab=F(sig(7,906),7**906)*prod(F(sig(p,h),p**h) for p,h in rows.items())*prod(F(sig(t,2),t*t) for t in free);assert ab>2 or 19 in set(rows)|free or c>cap;return
        t=n['p'];h=n['stop']; assert t in free and h%2==0 and h>=2 and t**(h-2)*c>(h+1)**2*cap;cnt[1]+=1
        for f in range(2,h,2):
            ds,ch=n['row'][str(f)];assert all(prime(z) and z!=7 and A%z and sig(t,f)%z==0 for z in ds);labels.update(ds);walk(ch,{**rows,t:f},(free|set(ds))-set(rows)-{t})
    walk(tree,{}, {3});M=7**depth;assert M>10**97*7**limit;bound=10**2400//(7**906*A*(2*M-1))
    for t in labels:
        assert (t+1)%M;h=2;n=t*t
        while n<=bound:
            y=(n*t-1)//(t-1)
            j=0
            while y%7==0:j+=1;y//=7
            if j<=limit:
                cnt[2]+=1;w=(-y)%M or M
                if w<10**97*7**j and y%w==0:
                    q=y//w;assert q<2*M-1 or q%4!=1 or (q+1)%M!=0
            h+=2;n*=t*t
    print('depth,jcap,ordinary nodes / tails / admissible exponents / labels',depth,limit,cnt,len(labels));assert cnt[:2]==[10217,2586] and len(labels)==6409
if __name__=='__main__':
    assert __debug__
    for d,j in [(116,0),(123,7),(162,47)]:main(d,j)
