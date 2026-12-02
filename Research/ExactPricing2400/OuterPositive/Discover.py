"""Discovery only: prime factor and recursive Pocklington proposals."""
import argparse
from functools import cache, lru_cache
import gzip,json
from math import gcd,prod
from pathlib import Path
import sys
from time import perf_counter

from Verify import H,n,T,accepts,net_tree
from Census import census
from sympy import factorint,isprime


PRIMES={}
@cache
def proof(r):
    if r<2**64:
        return [] if n.prime(r) else None
    if not isprime(r):return None
    acc=1; items=[]
    for p,e in sorted(factorint(r-1,limit=10000).items(),reverse=True):
        p=int(p);e=int(e);sub=proof(p)
        if sub is None:continue
        for w in range(2,100):
            if pow(w,r-1,r)==1 and gcd(pow(w,(r-1)//p,r)-1,r)==1:break
        else:continue
        items.append([p,e,w,sub]);acc*=p**e
        if acc*acc>r:
            PRIMES[str(r)]=items
            return items
    return None


@lru_cache(maxsize=20000)
def certified_factors(z,limit):
    return tuple(int(p) for p in factorint(z,limit=limit or None) if p>2 and proof(int(p)) is not None)


@lru_cache(maxsize=20000)
def priceable(r,minexp):
    try:return n.net(r,minexp)[0]
    except AssertionError:return None


def select(rs,z,used,priced):
    got=[]
    for r in sorted(set(rs)-used):
        if r==2 or (priced and r<=T) or r in n.REFUNDS or gcd(r,n.X*n.D*n.BANS)>1:continue
        a=n.value(z,r); a+=a%2
        if a<2 or priceable(r,a) is None:continue
        got.append([r,0,{}]);used.add(r)
    return got


def quick(q,i,j,opt):
    f=(q+1,q*q+q+1,q*q-q+1)
    sf=[set(certified_factors(u,opt.limit)) for u in f]
    z=prod(f)
    for priced in (True,False):
        roots=select(set().union(*sf),z,{q},priced)
        if accepts(q,i,j,priced,net_tree(q,roots,priced,lambda r:True)):
            return [priced,roots]
    if not opt.head:return None
    for priced in (True,False):
        roots=select(set().union(*sf),z,{q},priced)
        used={q}|{e[0] for e in roots}
        for v in sorted(roots,reverse=True):
            r=v[0]
            if priced and r<T:continue
            a=n.value(z,r);a+=a%2
            b=a+2*opt.head
            # Only modest finite heads; children can be large if the
            # factoring proposal happens to resolve them.
            for h in range(a,b,2):
                out=(r**(h+1)-1)//(r-1)
                if gcd(out,n.BANS)>1:continue
                rr=select(certified_factors(out,opt.child_limit),out,used,priced)
                if rr:v[2][str(h)]=rr
            if v[2]:
                v[1]=opt.head
                if accepts(q,i,j,priced,net_tree(q,roots,priced,lambda r:True)):
                    return [priced,roots]
    return None


def main(opt):
    t=perf_counter(); sc=census(opt.min_total)
    if opt.one_class:sc=[x for x in sc if x[1:]==tuple(opt.one_class)]
    if opt.sample_q:
        allowed=set(opt.sample_q)
        sc=[x for x in sc if x[0] in allowed]
        if {x[0] for x in sc}!=allowed:raise ValueError('target outside checked census')
    print('search',len(sc),'census time',perf_counter()-t,flush=True)
    old={}
    if opt.inherit:
        d=json.loads(gzip.decompress(opt.inherit.read_bytes()));old=d['roots'];PRIMES.update(d['primes'])
    fresh=set()
    for k,(q,i,j) in enumerate(sorted(sc,reverse=True),1):
        if str(q) not in old:
            hit=quick(q,i,j,opt)
            if hit:old[str(q)]=hit;fresh.add(q)
        if k%1000==0:print(k,'new',len(fresh),'total',len(old),'time',perf_counter()-t,flush=True)
    used=set()
    def register(rs):
        for r,_,branches in rs:
            if r>=2**64:used.add(str(r))
            for row in branches.values():register(row)
    for _,v in old.values():register(v)
    d={'roots':dict(sorted(old.items(),key=lambda x:int(x[0]))),'primes':{r:PRIMES[r] for r in sorted(used,key=int)}}
    path=opt.out.with_suffix('.tmp');path.write_bytes(gzip.compress(json.dumps(d,separators=(',',':')).encode()+b'\n',mtime=0));path.replace(opt.out)
    print('done',len(fresh),'total',len(old),'large primes',len(used),'time',perf_counter()-t,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--min-total',type=int,default=1)
    p.add_argument('--one-class',type=int,nargs=2)
    p.add_argument('--sample-q',type=int,nargs='+')
    p.add_argument('--limit',type=int,default=0)
    p.add_argument('--head',type=int,default=0)
    p.add_argument('--child-limit',type=int,default=1200)
    p.add_argument('--out',type=Path,default=H/'Outer.json.gz')
    p.add_argument('--inherit',type=Path)
    main(p.parse_args())
