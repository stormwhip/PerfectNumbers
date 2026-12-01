"""Standalone exact integer domain certificate generator/replayer, frozen (7,12) Residual4."""
from collections import Counter
from functools import cache
from hashlib import sha256
from math import gcd, isqrt, prod
from pathlib import Path
import argparse
import json

HERE = Path(__file__).resolve().parent
REL = Path('Research/GeminiMorning2400/Key7x12/Residual4.json')
FROZEN = Path('run_overnight/20261201T045645Z/repo')
RES = next((p for a in HERE.parents for p in (a/FROZEN/REL, a/REL) if p.is_file()), None)
B = 10**2400
Q = 16148168401
BASE = (19, 5)
BASES64 = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def must(ok, *msg):
    if not ok:
        raise ValueError(msg)


@cache
def prime64(n):
    if not 2 <= n < 2**64:
        return False
    if n % 2 == 0:
        return n == 2
    d, s = n - 1, 0
    while not d % 2:
        d //= 2
        s += 1
    for a in BASES64:
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x*x % n
            if x == n - 1:
                break
        else:
            return False
    return True


@cache
def sig(p, a):
    return (p**(a+1)-1)//(p-1)


def odd(p, a):
    return sig(p,a) // (2 if a%2 else 1)


def val(n, p):
    k = 0
    while n % p == 0:
        n //= p
        k += 1
    return k


def strip(n, s):
    while (g := gcd(n, s)) > 1:
        n //= g
    return n


def floor10(n):
    e = ((n.bit_length()-1)*30103)//100000
    while n >= 10**(e+1):
        e += 1
    while n < 10**e:
        e -= 1
    return e


def sieve(n):
    a = bytearray(b'\1')*n
    a[:2] = b'\0\0'
    for i in range(2,isqrt(n-1)+1):
        if a[i]:
            a[i*i::i] = b'\0'*((n-1-i*i)//i+1)
    return tuple(i for i in range(3,n,2) if a[i])


class Fact:
    """Find known prime factors by GCD descent, then retrieve their valuations."""
    def __init__(self, ps):
        self.ps = tuple(sorted(set(ps)))
        self.levels = [self.ps]
        while len(self.levels[-1]) > 1:
            a = self.levels[-1]
            self.levels.append(tuple(a[i]*a[i+1] if i+1<len(a) else a[i] for i in range(0,len(a),2)))

    def split(self, n):
        def rec(a, k, i):
            if k == 0:
                yield self.ps[i]
            else:
                row = self.levels[k-1]
                for j in (2*i,2*i+1):
                    if j < len(row) and (g := gcd(a,row[j])) > 1:
                        yield from rec(g,k-1,j)
        if not self.ps:
            return {}, n
        a = gcd(n,self.levels[-1][0])
        f = {} if a == 1 else {p:val(n,p) for p in rec(a,len(self.levels)-1,0)}
        return f, n//prod(p**e for p,e in f.items())


@cache
def modsig(p, a, m):
    # p-1 need not be invertible mod m; lift the numerator to (p-1)*m.
    return (pow(p,a+1,(p-1)*m)-1)//(p-1) % m


class State:
    def __init__(self, rows, ban=BASE):
        self.rows = dict(rows)
        self.fixed_euler = any(a%2 for _,a in rows)
        self.X = prod(p**a for p,a in rows)
        self.S = prod(odd(p,a) for p,a in rows)
        self.D = strip(self.S, prod(self.rows))
        self.ban = tuple(ban)
        self.capacity = {p:a-val(self.S,p) for p,a in rows}
        self.capacity_mods = tuple((p,p**(h+1)) for p,h in self.capacity.items() if h>=0)
        self.conflict = (
            sum(a%2 for _,a in rows)>1 or
            any(a%2 and (a%4!=1 or p%4!=1) for p,a in rows) or
            gcd(self.S*prod(self.rows),prod(ban))>1 or
            any(h<0 for h in self.capacity.values())
        )

    def good(self,p,a):
        return all(modsig(p,a,b)!=0 for b in self.ban) and all(
            modsig(p,a,m)!=0 for b,m in self.capacity_mods if b!=p
        )

    def abundancy_fixed(self):
        return prod(sig(p,a) for p,a in self.rows.items()), self.X


@cache
def least_candidate(p,h,step,ban,caps,hi):
    f = h + ((0 if step==2 else 1)-h)%step
    while f <= hi:
        if all(modsig(p,f,b)!=0 for b in ban) and all(modsig(p,f,m)!=0 for m in caps):
            return f
        f += step
    return None


def first_over(p, a, h=1):
    while p**h <= a:
        h += 1
    return h


def assess(st, fact):
    if st.conflict:
        return 'row/Euler/ban/capacity conflict'
    if st.X*st.D > B:
        return 'raw multiplier'
    d, anon = fact.split(st.D)
    base = st.X*anon
    fixed_num, fixed_den = st.abundancy_fixed()
    modes = [None] + ([] if st.fixed_euler else [p for p in d if p%4==1])
    slots = {}
    for p,h in d.items():
        hi = first_over(p, B//(st.X*(st.D//p**h)), h)-1
        caps = tuple(q**(c+1) for q,c in st.capacity.items())
        slots[p] = (least_candidate(p,h,2,st.ban,caps,hi),
                    least_candidate(p,h,4,st.ban,caps,hi) if p in modes else None)
    outcomes = []
    for ep in modes:
        powers = [(p,es[ep==p]) for p,es in slots.items()]
        if any(e is None for _,e in powers):
            outcomes.append('compulsory root no allowed exponent')
            continue
        mass = prod(p**e for p,e in powers)
        if base*mass > B:
            outcomes.append('simultaneous root minimum size')
            continue
        if fixed_num*prod(sig(p,e) for p,e in powers) > 2*fixed_den*mass:
            outcomes.append('simultaneous root minimum abundancy')
            continue
        return None
    return outcomes[0] if len(set(outcomes)) == 1 else 'mixed Euler outcomes'


def parent_rows(tag):
    k,j,v = map(int,tag.split(','))
    must(k==42 and j in (2,6) and v>0 and v%2==0, 'scope',tag)
    rows = [(7,12),(Q,k),(173,j),(3,v)]
    must(all(prime64(p) for p,_ in rows), 'prefix primality',tag)
    must(sig(7,12)==Q and sig(Q,42)%173==0, 'prefix compulsion',tag)
    # 19 is absent by canonical key. The fixed 7^12 and exact 3 exponent >=2
    # force 5 absent by abundancy, even if it were the Euler prime.
    must(sig(7,12)*sig(3,2)*6>2*7**12*3**2*5,'abundance ban')
    return rows


def domain(tag,p,fact):
    rows = parent_rows(tag)
    s = State(rows)
    must(not s.conflict and p not in s.rows and prime64(p) and s.D%p==0, 'pivot',tag,p)
    v = val(s.D,p)
    rest = s.X*s.D//p**v
    tail = first_over(p,B//rest,v)
    live = {'ordinary': [], 'Euler': []}
    rejected = {}
    for a in range(v,tail):
        if a%2 and (a%4!=1 or p%4!=1):
            rejected[a] = 'Euler shape'
            continue
        if not s.good(p,a):
            rejected[a] = 'ban/capacity equation'
            continue
        outcome = assess(State(rows+[(p,a)]),fact)
        if outcome:
            rejected[a] = outcome
        else:
            live['Euler' if a%2 else 'ordinary'].append(a)
    must(rest*p**tail>B and (tail==v or rest*p**(tail-1)<=B),'tail',tag,p)
    must(len(rejected)+sum(map(len,live.values()))==tail-v,'partition',tag,p)
    return {'pivot': p, 'valuation':v, 'tail':tail, 'rest_floor':floor10(rest), **live,
            'counts':dict(sorted(Counter(rejected.values()).items())),
            'rejected':{str(k):v for k,v in rejected.items()}}


def input_tags():
    must(RES is not None,'frozen residual not found')
    raw = RES.read_bytes()
    must(sha256(raw.replace(b'\r\n', b'\n')).hexdigest()=='e6d4d5403d4ccaf2af95ac2c72e3de5e168b49663e83a1551310fb5f1dadafd1','frozen residual hash mismatch')
    r = json.loads(raw)
    tags = [t for t,v in r['remaining'].items() if v is None]
    must(len(tags)==22 and len(r['remaining'])==55 and sum(len(v['exponents']) for v in r['remaining'].values() if v is not None)==154,'baseline')
    return tags


def make(limit, extras):
    ps = tuple(sorted(set(sieve(limit))|set(extras)))
    must(all(prime64(p) for p in ps),'factor subjects not prime64')
    f = Fact(ps)
    records = {}
    for tag in input_tags():
        d,_ = f.split(State(parent_rows(tag)).D)
        p = max(d)
        rec = domain(tag,p,f)
        records[tag] = rec
        print(f'{tag:9} r={p:17} tail={rec["tail"]:3} live={len(rec["ordinary"]):3}+{len(rec["Euler"]):3}',flush=True)
    return {'sieve_exclusive':limit,'extra_primes':list(extras),'records':records}


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--generate',action='store_true')
    a.add_argument('--limit',type=int,default=50000)
    a.add_argument('--extra',type=int,nargs='*',default=())
    a.add_argument('--name',default='Domains.json')
    args = a.parse_args()
    must(Path(args.name).name==args.name,'output name must be local')
    dst = HERE/args.name
    if args.generate:
        d = make(args.limit,args.extra)
        dst.write_text(json.dumps(d,indent=2)+'\n',encoding='utf-8')
    else:
        d = json.loads(dst.read_bytes())
        must(d==make(d['sieve_exclusive'],d['extra_primes']),'domain certificate mismatch')
    vals = d['records'].values()
    n, e = (sum(len(r[k]) for r in vals) for k in ('ordinary','Euler'))
    print('PASS parents=',len(vals),'ordinary=',n,'Euler=',e,'retained=',n+e,'explicit excluded=',sum(sum(r['counts'].values()) for r in vals),flush=True)


if __name__=='__main__':
    main()
