"""Optional forest search, never a verifier. Writes only the sibling Work directory.

See Proof.md for the certificate math, setup, and independent replays.
"""
import argparse
from fractions import Fraction
from functools import cache
import gzip
from hashlib import sha256
import json
from math import gcd, log10, prod
import mmap
from pathlib import Path
import shutil
import struct
import subprocess
import sys

from sympy import divisors, factorint, isprime, primerange

HERE = Path(__file__).resolve().parent
WORK = HERE/'Work'
R = HERE.parents[1]
sys.path[:0] = [str(R/p) for p in ('ProofTreeV22', 'Nov25/Compose')]
import Compose as C
from BigPrime import certify_ecpp, prime64

Q = 109912203092239643840221
MASK = (1 << 64)-1
ENTRY = struct.Struct('<QQQI4x')
BRANCHES = {
    't18f4': ([(682621057,4)], [], [], {}),
    'whole': ([], [], [], {}),
    'E5': ([(5,1),(3,2)], [], [], {}),
    'not5': ([], [], [5], {}),
    'no5ex3': ([(3,2)], [], [5], {}),
    'no5hi3': ([], [], [5], {3:4}),
    'not5not7': ([], [], [5,7], {}),
    'not5not7ex3': ([(3,2)], [], [5,7], {}),
    'not5not7hi3': ([], [], [5,7], {3:4}),
    'yes7': ([], [7], [5], {}),
    'yes7ex3': ([(3,2)], [7], [5], {}),
    'yes7hi3': ([], [7], [5], {3:4}),
    'yes7ex3ex7': ([(3,2),(7,2)], [], [5], {}),
    'yes7ex3hi7': ([(3,2)], [7], [5], {7:4}),
    'yes3not5': ([], [3], [5], {}),
    'yes5not3': ([], [5], [3], {}),
    'yes3': ([], [3], [], {}),
    'yes5': ([], [5], [], {}),
    'yes35': ([], [3,5], [], {3:6,5:6}),
    'not35': ([], [], [3,5], {}),
}


class Bank:
    """The optional Cunningham-style WSL bank is read-only discovery input."""
    def __init__(self, directory):
        self.data = (directory/'facts.dat').open('rb')
        with (directory/'facts.idx').open('rb') as fi:
            self.index = mmap.mmap(fi.fileno(), 0, access=mmap.ACCESS_READ)

    @cache
    def lookup(self, p, d):
        a, b = 14695981039346656037, 1099511628211 ^ 0x9e3779b97f4a7c15
        for c in f'{p} {d}'.encode('ascii'):
            a = ((a^c)*1099511628211) & MASK
            b = ((b^c)*0xbf58476d1ce4e5b9) & MASK
            b ^= b >> 31
        lo, end = 0, len(self.index)//ENTRY.size
        hi = end
        while lo < hi:
            mid = (lo+hi)//2
            if ENTRY.unpack_from(self.index, mid*ENTRY.size)[:2] < (a,b):
                lo = mid+1
            else:
                hi = mid
        out = []
        while lo < end:
            h,j,p,k = ENTRY.unpack_from(self.index, lo*ENTRY.size)
            if (h,j) != (a,b):
                break
            self.data.seek(p)
            out.extend(map(int,self.data.read(k).split()))
            lo += 1
        return tuple(out)


@cache
def sigma(p,e):
    return (p**(e+1)-1)//(p-1)


@cache
def abundancy(p,e):
    return Fraction(sigma(p,e),p**e)


def minimum(p, need, fixed):
    even = need+need%2
    return even if fixed or p%4 != 1 else min(even,need+(1-need)%4)


def hints(path):
    return set(map(int,path.read_text(encoding='ascii').split())) if path.is_file() else set()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('t', type=int, choices=range(1,104), metavar='t')
    cli.add_argument('--head', type=int, default=40)
    cli.add_argument('--rounds', type=int, default=360)
    cli.add_argument('--branch', choices=BRANCHES, default='whole')
    cli.add_argument('--bank', type=Path, default=Path('/home/storm/opn'))
    cli.add_argument('--gp', default=shutil.which('gp') or str(WORK/'pari/usr/bin/gp'))
    cli.add_argument('--revisit', action='store_true', help='ignore cached tried row set, retaining owned edges')
    cli.add_argument('--saturated', action='store_true', help='filter additional outputs into fully supplied exact rows')
    cli.add_argument('--t1-caps', action='store_true', help='use the checkable t1 receiver maximum exponents')
    cli.add_argument('--exact', type=int, nargs=2, metavar=('PRIME','EXP'), action='append', default=[],
                     help='experimental additional exact row; creates a distinct Work checkpoint')
    cli.add_argument('--min', type=int, nargs=2, metavar=('PRIME','EXP'), action='append', default=[],
                     help='experimental lower exponent at an already forced root')
    args = cli.parse_args()
    if not (1 <= args.head <= 1024 and args.rounds >= 1):
        cli.error('use head 1..1024 and a positive rounds count')
    t, branch, head = args.t, args.branch, args.head
    if args.t1_caps:
        if t != 1:
            cli.error('t1 receiver caps require t=1')
        sys.path.insert(0,str(HERE.parent/'T1Only3'))
        from Capped import install
        install(C)
        sys.path.pop(0)
    if ((branch=='t18f4' and t!=18) or
            (branch in {'E5','not5','no5ex3','no5hi3','not5not7','not5not7ex3','not5not7hi3',
                    'yes7','yes7ex3','yes7hi3','yes7ex3ex7','yes7ex3hi7'} and t != 2) or
            (branch in {'yes3','yes5','yes35','not35','yes3not5','yes5not3'} and t != 1)):
        cli.error('support branch and first valuation do not match')
    WORK.mkdir(exist_ok=True)
    stem = f'{t}{"-"+branch if branch != "whole" else ""}'
    if any(p < 3 or e < 1 or e > 6000 for p,e in args.exact+args.min):
        cli.error('rows require prime >=3 and exponent 1..6000')
    tag = ''.join(f'-x{p}e{e}' for p,e in sorted(args.exact)) + ''.join(f'-m{p}e{e}' for p,e in sorted(args.min))
    if len(tag) > 90:
        tag = '-x'+sha256(tag.encode('ascii')).hexdigest()[:24]
    ordinary_path = WORK/f'{stem}{tag}.grow.json'
    path = WORK/f'{stem}{tag}{"-sat" if args.saturated else ""}{"-capped" if args.t1_caps else ""}.grow.json'
    if branch in ('yes7ex3ex7','yes7ex3hi7'):
        fallback = f'{t}-yes7ex3'
    elif branch in ('not5not7ex3','not5not7hi3'):
        fallback = f'{t}-no5'+('ex3' if branch.endswith('ex3') else 'hi3')
    elif branch in ('no5ex3','no5hi3','yes7','yes7ex3','yes7hi3','not5not7'):
        fallback = f'{t}-not5'
    else:
        fallback = str(t)
    bpath = WORK/f'{stem}.grow.json'
    source = path if path.exists() else ordinary_path if ordinary_path.exists() else bpath if bpath.exists() else WORK/f'{fallback}.grow.json'
    book = json.loads(source.read_bytes()) if source.exists() else dict(ec={}, pock={}, edges=[], seen=[])
    ec, pk = book['ec'], book['pock']
    old_ec = json.loads((R/'Dec04Frontier2400/LowKeys/Registry.json').read_bytes())['ecpp']
    bank = Bank(args.bank) if (args.bank/'facts.idx').is_file() and (args.bank/'facts.dat').is_file() else None
    trial = tuple(primerange(3,30001))

    @cache
    def prime(n):
        if n < 2**64:
            return prime64(n)
        k = str(n)
        if k in ec or k in pk:
            return True  # warm discovery only; production must independently replay
        if k in old_ec:
            ec[k] = old_ec[k]
            return certify_ecpp(n,ec[k])
        p = R/'NightOrder/ECPP'/(sha256(k.encode()).hexdigest()[:24]+'.json.gz')
        if p.is_file():
            rows = json.loads(gzip.decompress(p.read_bytes()))
            if certify_ecpp(n,rows):
                ec[k] = rows
                return True
        if n.bit_length() > 1400 or not isprime(n):
            return False
        fs = factorint(n-1,limit=500) if n.bit_length()<725 else {}
        proved = [(int(p),int(e)) for p,e in fs.items() if p<n and isprime(p) and prime(int(p))]
        if prod(p**e for p,e in proved)**2 > n:
            out = []
            for p,e in proved:
                a = next((a for a in range(2,100)
                          if pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//p,n)-1,n)==1), None)
                if a is None:
                    break
                out.append([p,e,a])
            else:
                pk[k] = out
                return True
        if Path(args.gp).is_file() or shutil.which(args.gp):
            try:
                gp = subprocess.run([args.gp,'-s','128M','-fq'], input=f'print(primecert({n}))\nquit\n',
                                    text=True, capture_output=True, timeout=7, check=True)
                rows = json.loads(gp.stdout)
                if certify_ecpp(n,rows):
                    ec[k] = rows
                    return True
            except (OSError, subprocess.SubprocessError, ValueError, TypeError):
                pass
        return False

    @cache
    def factors(p,e,rem):
        fs = {q for d in divisors(e+1) if d>1 for q in bank.lookup(p,d)} if bank else set()
        fs.update(q for q in trial if rem%q == 0)
        fs.update(hints(WORK/f'ecm.{p}.{e}'))
        got = {q for q in fs if q>2 and rem%q==0 and prime(q)}
        for q in got:
            while rem%q == 0:
                rem //= q
        if rem > 1:
            if prime(rem):
                got.add(rem)
            elif rem.bit_length() < 1000:
                got.update(int(q) for q in factorint(rem,limit=2000,use_ecm=False) if q>2 and prime(int(q)))
        return tuple(sorted(got, reverse=True))

    append, present, absent, low = BRANCHES[branch]
    append = [*append,*(tuple(z) for z in args.exact)]
    rows = [(19,18),(Q,t),*append]
    rowset = {p for p,e in rows}
    if len(rows) != len(rowset) or any(not prime(p) for p,e in args.exact):
        cli.error('repeated base or exact base not certified by discovery')
    if any(e < low.get(p,1) for p,e in rows):
        cli.error('exact exponent contradicts branch lower bound')
    present = [p for p in present if p not in rowset]
    low = {p:e for p,e in low.items() if p not in rowset}
    for p,e in args.min:
        if p in rowset or not prime(p):
            cli.error('minimum must name a certified, non-exact root')
        low[p] = max(low.get(p,1),e)
    seed = C.State(rows,present=present,absent=absent)
    d = seed.D
    candidates = hints(WORK/f'{t}.allow') | hints(WORK/f'{t}.hints') | set(book.get('roots',()))
    candidates.update(factors(Q,t,d))
    for p,e in append:
        candidates.update(q for q in factors(p,e,sigma(p,e)) if d%q==0)
    roots = sorted({p for p in candidates|set(low) if d%p == 0 and p not in absent and prime(p)} | set(present))
    if not set(low) <= set(roots):
        cli.error('every minimum exponent must be rooted in known forced support')
    min_i = prod(abundancy(p,e) for p,e in rows)
    min_i *= prod(abundancy(p,minimum(p,max(1,C.valuation(d,p),low.get(p,0)),seed.fixed_euler)) for p in roots)
    bad = sorted(set(absent) | {p for p in trial[:120] if p not in seed.rows and p not in roots and
                                min_i*abundancy(p,minimum(p,1,seed.fixed_euler)) > 2})
    state = C.State(rows,present=present,absent=bad,lo=low)
    print('roots', roots, 'bans', bad, flush=True)
    if state.conflict or min_i > 2:
        print('discovery conflict; needs independent proof', flush=True)
        return
    # If an exact row is fully supplied by other fixed rows, no unknown
    # component may emit its base. Compose's row filters can price that
    # condition without a structural support ban in the original state.
    saturated = tuple(sorted(p for p,e in rows if C.valuation(state.S,p) == e)) if args.saturated else ()
    state.bad = (*state.bad,*saturated)
    print('saturated fixed outputs',saturated,flush=True)
    pending = {p:z for p,z in book['edges'] if p not in bad and p not in state.rows and p not in roots and d%p}
    owners = {}
    reached = set(roots)
    while wave := {p:z for p,z in pending.items() if z in reached}:
        owners.update(wave)
        reached.update(wave)
        pending = {p:z for p,z in pending.items() if p not in reached}
    seen = {tuple(x) for x in book['seen']} if source == path and not args.revisit else set()

    def save():
        book.update(roots=roots,bad=bad,t=t,head=head,branch=branch,rows=rows,present=present,
                    edges=sorted(owners.items()),seen=sorted(seen))
        tmp = path.with_suffix('.tmp')
        tmp.write_text(json.dumps(book,separators=(',',':'))+'\n',encoding='ascii')
        tmp.replace(path)

    for iteration in range(args.rounds):
        forest = C.Forest(state,roots,sorted(owners.items()),head,record=True)
        lower, mark = forest.lower()
        witness = list(forest.witness(mark))
        print(t,branch,iteration,len(owners),round(log10(lower),5),
              [(p,e) for p,e,_ in witness if p in roots], flush=True)
        save()
        if lower > C.B:
            print('candidate strict forest; needs independent replay', flush=True)
            break
        added = {}
        for p,e,rem in witness:
            if rem<=1 or (p,e) in seen:
                continue
            seen.add((p,e))
            for q in factors(p,e,rem):
                if q not in forest.V and q not in state.rows and q not in state.bad and d%q:
                    added.setdefault(q,p)
        if not added:
            print('stall', sorted(((len(str(r)),p,e) for p,e,r in witness),reverse=True)[:15],flush=True)
            break
        owners.update(added)
    save()


if __name__ == '__main__':
    main()
