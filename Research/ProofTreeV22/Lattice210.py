"""Replay h210 by reusing checked h212 bands and an exact covering supplement."""
from collections import defaultdict
from hashlib import sha256
import gzip
import json
from math import comb, gcd, isqrt

from Lattice212 import Divisors, HERE, need, receipt

DIGEST = '2c4faceacbcd1a14c5a4c28869482f6122870c89ae6ac9db74c4e6cfd92ce2af'
SMALL = {2,3,5,7,11,13,17,19,23,29,31}


def ceildiv(a,b):
    return -((-a)//b)


def primitive(a):
    while a and not a[-1]:
        a.pop()
    if not a:
        return a
    g=gcd(*a)
    return [v//g for v in a]


def polynomial_gcd(a,b):
    while b:
        while len(a)>=len(b):
            k=len(a)-len(b)
            x,y=a[-1],b[-1]
            a=primitive([v*y-(x*b[i-k] if i>=k else 0) for i,v in enumerate(a)])
        a,b=b,a
    return a


class ReuseDivisors:
    """Intersect proven progression bands; every uncovered offset is a hard failure."""
    def __init__(self):
        old=receipt(HERE/'Certificates/Q46F16H212.json.gz')
        self.old=Divisors(old)
        path=HERE/'Certificates/Q46F16H210.json.gz'
        need(path.stat().st_size<=1_000_000 and sha256(path.read_bytes()).hexdigest()==DIGEST,
             'h210 supplement digest')
        with gzip.open(path,'rb') as stream:
            raw=stream.read(2_000_001)
        need(len(raw)<=2_000_000,'h210 supplement expansion limit')
        data=json.loads(raw)
        need(type(data) is dict and data.keys()=={'rows','direct'}
             and len(data['rows'])==174 and len(data['direct'])==8, 'h210 supplement dimensions')
        self.idx=defaultdict(list)
        for key in old:
            self.idx[key[:3]].append((key[3],key[4],0))
        self.extra={}
        self.direct=set()
        self.used=set()
        self.total_direct=0
        for row in data['rows']:
            need(type(row) is list and len(row)==11, 'h210 row shape')
            key=tuple(row[:5]); self.bounds(key)
            d,k,t,p,coeffs,primitive_mode=row[5:]
            need(all(type(v) is int for v in (d,k,t,p)) and 1<=k<d<=12 and p in SMALL
                 and type(primitive_mode) is bool and 1<=len(coeffs)<=min(d,5), 'h210 row mode')
            need(all(type(c) is list and len(c)==d and all(type(v) is int and v.bit_length()<=5200 for v in c)
                     for c in coeffs), 'h210 row coefficient bound')
            need(key not in self.extra and key not in old,'duplicate h210 supplement key')
            self.extra[key]=(d,k,t,p,coeffs,primitive_mode)
            self.idx[key[:3]].append((key[3],key[4],1))
        for row in data['direct']:
            key=tuple(row);self.bounds(key)
            need(key not in self.direct and key not in self.extra and key not in old,'duplicate direct range')
            self.direct.add(key)
            self.idx[key[:3]].append((key[3],key[4],2))
        for records in self.idx.values():
            records.sort()

    @staticmethod
    def bounds(key):
        need(len(key)==5 and all(type(v) is int for v in key),'h210 interval shape')
        z,m,r,l,u=key
        need(1<=l<=u<=z<2**2048 and 0<=r<m<2**1024 and gcd(m,z)==1,'h210 interval bounds')

    def verify_extra(self,key):
        z,m,r,l,u=key
        d,k,t,p,rows,primitive_mode=self.extra[key]
        lo,hi=ceildiv(l-r,m),(u-r)//m
        need(lo<=t<=hi,'h210 center outside interval')
        X=max(t-lo,hi-t)
        a=((r+m*t)*pow(m,-1,z))%z
        # Rank-four single-row receipts used the canonical nonnegative
        # representative; the older and centered high-rank rows used signed a.
        if (not primitive_mode or k!=1) and a>z//2:
            a-=z
        ps=[]
        for row in rows:
            out=[0]*d
            for i,c in enumerate(row):
                s=min(i,k)
                v=i-s
                c*=z**(k-s)
                for j in range(s+1):
                    out[v+j]+=c*comb(s,j)*a**(s-j)
            need(any(out) and sum(abs(c)*X**j for j,c in enumerate(out))<l**k,'h210 unproved lattice norm')
            ps.append(primitive(out) if primitive_mode else out)
        if primitive_mode:
            g=ps[0]
            for q in ps[1:]:
                g=polynomial_gcd(g,q)
            ps=[g]
        need(all(any(sum(c*t**j for j,c in enumerate(pol))%p for pol in ps) for t in range(p)),
             'h210 unproved modular non-vanishing')

    def band(self,z,m,r,l,u):
        if l>u:
            return
        start,end=ceildiv(l-r,m),(u-r)//m
        for l1,u1,source in self.idx[z,m,r]:
            a,b=ceildiv(l1-r,m),(u1-r)//m
            if b<start:
                continue
            if a>end:
                break
            if start<a:
                yield from self.scan(z,m,r,start,a-1,limit=450)
            key=z,m,r,l1,u1
            if key not in self.used:
                if source==0:
                    need(not list(self.old.band(*key)) and key in self.old.used,'h212 band not certified')
                elif source==1:
                    self.verify_extra(key)
                self.used.add(key)
            if source==2:
                yield from self.scan(z,m,r,max(start,a),min(end,b),limit=350_000)
            start=max(start,b+1)
            if start>end:
                return
        yield from self.scan(z,m,r,start,end,limit=450)

    def scan(self,z,m,r,a,b,*,limit):
        n=max(0,b-a+1)
        need(n<=limit,'uncovered h210 lattice range exceeds direct cap')
        self.total_direct+=n
        need(self.total_direct<=500_000,'h210 direct replay budget')
        yield from (v for v in range(r+m*a,r+m*(b+1),m) if z%v==0)

    def divisors(self,z,m,r,l,u,order):
        need(gcd(z,m)==gcd(r,m)==1, 'h210 original progression not invertible')
        mid=isqrt(z)
        # Old phi11 bands use the same refined progression. Keep older
        # unrefined covered bands too; then refine any uncovered ranges.
        for lo,hi,res,inv in ((l,min(u,mid),r,False),
                                    (ceildiv(z,u),z//max(l,mid+1),z*pow(r,-1,m)%m,True)):
            if lo>hi:
                continue
            if order and m%order:
                M=m*order
                R=r+m*((1-r)*pow(m,-1,order)%order)
                rr=z*pow(R,-1,M)%M if inv else R
            else:
                M,rr=m,res
            positions=ceildiv(lo-res,m),(hi-res)//m
            first,last=positions
            for a,b,_ in self.idx[z,m,res] if M!=m else ():
                a,b=ceildiv(a-res,m),(b-res)//m
                if b<first:
                    continue
                if a>last:
                    break
                if a>first:
                    yield from ((z//c if inv else c) for c in self.band(z,M,rr,max(lo,res+m*first),min(hi,res+m*(a-1))))
                yield from ((z//c if inv else c) for c in self.band(z,m,res,max(lo,res+m*max(a,first)),min(hi,res+m*min(b,last))))
                first=max(first,b+1)
                if first>last:
                    break
            if first<=last:
                yield from ((z//c if inv else c) for c in self.band(z,M,rr,max(lo,res+m*first),hi))

    def finish(self):
        need(len(self.old.used)==733,'incomplete h210 reuse of h212 bands')
        unused=(self.extra.keys()|self.direct)-self.used
        need(len(unused)<=8,'unscoped or unusable h210 supplement rows')
        # Coordinate partitions can shadow some extra rows. Norm-check any
        # unused lattice row as evidence, but never let it fill a coverage gap.
        for key in unused & self.extra.keys():
            self.verify_extra(key)
        return len(self.old.used),len(self.extra),self.total_direct
