"""Exact integer-lattice replay of the entire pinned q10 f16.h212 cell.

LLL supplied discovery rows only. Replay uses stdlib arithmetic, earlier
checked reserve inequalities, and the authenticated historical q46 prime.
"""
import gzip
from hashlib import sha256
import json
from math import comb, gcd, isqrt, prod
from pathlib import Path
import sys
from time import process_time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import Verify as V
import Frontier as F
import LTEReserve as R
from BigPrime import _historical_q46, Q46

NAME = '19x46.q10.f16.h212'
DIGEST = '7e042c1b4daf490fc846d9ba6cb434fd177df5201dc03ee935f84ff808c4f4b8'
FACTORS = (7, 79, 2131, 111317, 5715217, 11929279)


def need(value, detail):
    if not value:
        raise ValueError(detail)


def receipt(path):
    need(path.stat().st_size <= 2_000_000, 'lattice receipt compressed size')
    need(sha256(path.read_bytes()).hexdigest() == DIGEST, 'lattice receipt digest')
    with gzip.open(path, 'rb') as stream:
        raw = stream.read(4_000_001)
    need(len(raw) <= 4_000_000, 'lattice receipt expanded size')
    rows = json.loads(raw)
    need(type(rows) is list and len(rows) == 733, 'lattice band count')
    lookup = {}
    for record in rows:
        need(type(record) is list and len(record) == 9 and all(type(x) is int for x in record[:8]), 'lattice record shape')
        z, m, r, lo, hi, d, k, mode, coeffs = record
        need(1 <= lo <= hi <= z < 2**2048 and 0 <= r < m < 2**1024, 'lattice interval bounds')
        need(1 <= k < d <= 12 and mode == 2 and type(coeffs) is list and 1 <= len(coeffs) <= 2, 'lattice mode')
        need(all(type(row) is list and len(row) == d and all(type(x) is int and x.bit_length() <= 5200 for x in row)
                 for row in coeffs), 'lattice row bounds')
        key = z,m,r,lo,hi
        need(key not in lookup, 'duplicate lattice interval')
        lookup[key] = d,k,coeffs
    return lookup


class Divisors:
    def __init__(self, rows):
        self.rows = rows
        self.used = set()
        self.boxes = 0

    def band(self, z, m, r, lo, hi):
        self.boxes += 1
        need(self.boxes <= 3000, 'lattice interval cap')
        xl, xh = (lo-r + m-1)//m, (hi-r)//m
        if xh-xl < 25:
            yield from (r+m*x for x in range(xl,xh+1) if z % (r+m*x) == 0)
            return
        key = z,m,r,lo,hi
        if key not in self.rows:
            if hi.bit_length()-lo.bit_length() <= 2:
                raise ValueError('missing exact lattice band')
            pivot = (1 << ((lo.bit_length()+hi.bit_length())//2))-1
            yield from self.band(z,m,r,lo,pivot)
            yield from self.band(z,m,r,pivot+1,hi)
            return
        d,k,rows = self.rows[key]
        self.used.add(key)
        a = ((r+m*xl)*pow(m,-1,z)) % z
        if a > z//2:
            a -= z
        x = xh-xl
        parity = [False, False]
        for row in rows:
            out = [0]*d
            for i,c in enumerate(row):
                j = min(i,k)
                t = i-j
                c *= z**(k-j)
                for s in range(j+1):
                    out[t+s] += c * comb(j,s) * a**(j-s)
            need(any(out) and sum(abs(c)*x**s for s,c in enumerate(out)) < lo**k, 'unproved lattice norm')
            parity[0] |= bool(out[0] % 2)
            parity[1] |= bool(sum(out) % 2)
        need(all(parity), 'potential integer root in lattice band')

    def divisors(self, z, m, r, lo, hi):
        # For this cyclotomic component, a prime divisor of Phi_11(Q46)
        # has order 11 (the only exceptional prime is 11, checked absent).
        if z == sum(Q46**i for i in range(11)) and z % 11 and m % 11:
            r += m*((1-r)*pow(m,-1,11) % 11)
            m *= 11
        need(gcd(r,m)==gcd(z,m)==1, 'unsupported gcd in lattice progression')

        def intervals(low, high, res):
            while low <= high:
                end = min(high, (low<<48)-1)
                yield from self.band(z,m,res,low,end)
                low = end+1

        mid = isqrt(z)
        yield from intervals(lo,min(hi,mid),r)
        lo = max(lo,mid+1)
        if lo <= hi:
            complement_r = z*pow(r,-1,m) % m
            yield from (z//c for c in intervals((z+hi-1)//hi,z//lo,complement_r))


def certify(bound, st, ar, height=212):
    # These two discovery receipts have exact, non-substitutable seed signatures.
    need(height in (210,212) and bound==10**2400
         and st.exact == ((19,46), (23,height), (4098026841288271,16), (Q46,10))
         and not st.ban and not st.present, 'lattice receipt only supports its exact pinned cell')
    started = process_time()
    if height==210:
        from Lattice210 import ReuseDivisors
        tool=ReuseDivisors()
    else:
        tool = Divisors(receipt(HERE / 'Certificates/Q46F16H212.json.gz'))
    p,w,f = 23,9,9
    ex = st.ban | dict(st.exact).keys()
    g = dict(st.exact)[p]-V._vp(ar.sigma,p)[0]
    C,H,U = bound//ar.x, bound//(ar.x*ar.d), ar.x//gcd(ar.x,ar.sigma)
    need(g==height-1 and not (ar.conflict or st.euler) and H>=1, 'unexpected lattice scope')
    blocks = V._block_partition(st, ar)
    env = R.measure(p,g,C,H,ar.d,blocks,ex,w,f,fixed=True)
    nonlinear = R._scaled_nonlinear(env,p,w,f)
    need(nonlinear['roots']==1120 and nonlinear['exterior']==0, 'unexpected nonlinear census')
    need(all(V._prime(q) for q in FACTORS), 'unproved explicit factor')
    named, residuals = [], []
    for z in blocks:
        for q in FACTORS:
            a,z = V._vp(z,q)
            if a:
                named.append((q,a))
        if z>1:
            residuals.append(z)
    expected = FACTORS if height==212 else (111317,)
    need(sorted(q for q,_ in named)==list(expected) and prod(q**a for q,a in named)*prod(residuals)==ar.d,
         'incomplete factor partition')
    order={}
    if height==210:
        for b,e in st.exact:
            for n in (11,17,211):
                if (e+1)%n or not V._prime(n):
                    continue
                phi=(b**n-1)//(b-1)
                for z in residuals:
                    if phi%z==0 and z%n:
                        need(z not in order,'ambiguous h210 residue order')
                        order[z]=n
        need(len(order)==len(residuals),'missing h210 prime divisor order')

    premium = prod(V._completion(st,z,V.MAX_CUT,ordinary_block=True) for z in blocks)
    r,o = env['rebate'],env['exterior_rebate']
    K = H**f*ar.d**(f-1)*r.numerator*o.numerator**f//(r.denominator*o.denominator**f)
    m = p**g
    weight = p**(w*f)
    windows = probes = 0
    for j in range(g,-1,-1):
        if not K:
            break
        M,d,deep = 4*m,2*m-1,2*m*p-1
        lower = max(5,d)
        W0 = m//gcd(m,U)
        hi = min(ar.d,R.iroot(K,f-1),2*H*U-1)
        ext = min(H//premium,H//W0,(isqrt(1+8*H*U)-1)//2,R.iroot(K,f))
        need(R._progression(lower,ext,d,M)[1]==0,'unresolved exterior Euler window')

        def screen(q):
            if q in ex or q % (M*p)==deep or (ar.d//q)%q==0 or R._lte._small_composite(q):
                return
            t=(q+1)//2
            W=t//gcd(t,U)
            if W>H or gcd(W,ar.x*prod(st.ban))>1:
                return
            if any(pow(b,q-1,q)!=1 for b in (2,3,5,7,11) if b<q):
                return
            raise ValueError('unresolved internal Euler base')

        if W0<=H:
            for q,a in named:
                if a==1 and lower<=q<=hi and q%M==d:
                    screen(q)
            for z in residuals:
                upper = min(hi,z)
                if upper<lower:
                    continue
                q,n = R._progression(lower,upper,d,M)
                c,k = R._progression((z+upper-1)//upper,z//lower,z*pow(d,-1,M)%M,M)
                if min(n,k)<=500:
                    probes+=min(n,k)
                    need(probes<=150_000,'linear direct-division cap')
                    candidates = (v for v in range(q,q+n*M,M) if z%v==0) if n<=k else (
                        z//v for v in range(c,c+k*M,M) if z%v==0)
                else:
                    windows+=1
                    need(windows<=100,'lattice window cap')
                    candidates = (tool.divisors(z,M,d,lower,upper,order[z]) if height==210
                                  else tool.divisors(z,M,d,lower,upper))
                for q in candidates:
                    if lower<=q<=upper and q%M==d:
                        screen(q)
        K//=weight
        m//=p
    need(windows==(76 if height==210 else 74) and probes==24, 'unexpected direct census')
    if height==210:
        historical,extra,direct=tool.finish()
    else:
        need(tool.used==tool.rows.keys(),'incomplete h212 lattice packet coverage')
        historical,extra,direct=0,len(tool.used),0
    return {'windows': windows, 'reused_bands': historical, 'bands':extra, 'direct_probes': probes+direct,
            'cpu_seconds': process_time()-started}


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('run with assertions enabled')
    registry, _ = _historical_q46(F.REPO / 'Research/Night2400/C11/DeepLeaves.json.gz')
    bound, st = V._seed(F.open_queries()[NAME].seed(registry=registry), registry=registry)
    print(f'PROVED {NAME};', certify(bound, st, V._arithmetic(st)))
