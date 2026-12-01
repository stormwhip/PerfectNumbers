#!/usr/bin/env python3
"""Replay exact 42,10,46#16 and earlier #18 to close the whole parent."""
from argparse import ArgumentParser
from math import gcd,isqrt,prod
from pathlib import Path
import json,subprocess,sys

if not __debug__:
    raise SystemExit('Proof verification requires assertions; do not run with -O')
sys.set_int_max_str_digits(0)
HERE=Path(__file__).resolve().parent
MARK='Research/GeminiMorning2400/Key7x12/Verify7x12.py'
CANDIDATES=list(HERE.parents)+[x/'run_overnight/20261201T045645Z/repo' for x in HERE.parents]
DEFAULT_REPO=next((p for p in CANDIDATES if (p/MARK).is_file()),None)


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--repo',type=Path,default=DEFAULT_REPO)
    ap.add_argument('--rough',type=Path,default=HERE/'Rough')
    ap.add_argument('--independent-rough',type=Path)
    ap.add_argument('--workers',type=int,choices=range(1,9),default=5)
    ap.add_argument('--independent-seconds',type=int,default=300)
    args=ap.parse_args()
    if args.repo is None or not (args.repo/MARK).is_file():ap.error('--repo must select the frozen repository checkout')
    mod=(args.repo/MARK).resolve(); sys.path.insert(0,str(mod.parent)); import Verify7x12 as v
    B=10**2400; P=1050148826719336195721; A=16148168401; parent='42,10,46'
    assert json.loads((mod.parent/'Residual4.json').read_bytes())['remaining'][parent]=={'pivot':P,'exponents':[16,18]}
    base=v.space()[parent]; assert base==[(7,12),(A,42),(173,10),(3,46)]
    rows=base+[(P,16)]; bank=json.loads((mod.parent/'Certs/PrimeBank7x12.json').read_bytes())
    extra=json.loads((HERE/'Parent46.json').read_bytes()); prim=v.IndepPrimes(bank['ecpp']|extra['ecpp'],bank['pocklington'],v.K712.prime_checker())
    for n in sorted(map(int,extra['pocklington'])):
        info=extra['pocklington'][str(n)]; fs=[tuple(map(int,x)) for x in info['factors']]
        assert len(fs)==len(dict(fs)) and all(1<q<n and k>=1 and prim.prime(q) for q,k in fs)
        F=prod(q**k for q,k in fs); assert F*F>n and (n-1)%F==0
        for q,_ in fs:
            a=int(info['witness'][str(q)])
            assert 1<a<n and pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//q,n)-1,n)==1
        prim.ok.add(n)
    assert all(prim.prime(q) and f%2==0 for q,f in rows)
    cert=extra['forest16']; assert cert['tag']==parent+'#16'; ab=tuple(cert['absent']); assert ab==(5,11,13)
    v.assert_abundancy_ban712(rows,ab)
    s=v.IndepState(rows,absent=ab); t=v.C.State(rows,absent=ab)
    assert not s.conflict and not t.conflict and s.D==t.D and s.base==t.base
    r=cert['roots']; e=[tuple(x) for x in cert['owners']]; head=cert['head']
    assert v.validate_shape_indep(s,r,e,head) and all(prim.prime(q) for q in r+list(dict(e)))
    v.C.validate_forest(t,r,e,head,prim.prime)
    tr={}; L=v.forest_lower_indep(s,r,dict(e),head,record=tr); fr=v.C.Forest(t,r,e,head)
    assert L==fr.lower()[0]==int(cert['bound']) and 10**2379<=L<10**2380
    L0=tr['base']*prod(tr['nodes'][q,h,0] for q,h in tr['c'].items())
    assert L0==fr.base*prod(fr.node(q,h,0) for q,h in fr.c.items()) and L0>B
    R=34894973940; xs=[]
    for a,d,c,count in [(A,43,7439,35767957),(P,17,1,93892229)]:
        x=v.sigma(a,d-1); assert x%c==0 and v.is_prime64(d); x//=c
        assert x>1 and isqrt(x)**2!=x and gcd(x,2*d)==1; xs.append(x)
        k=(R-1)//(2*d); specs=list(map(str,(a,d,c,R)))
        out=subprocess.run([str(args.rough.resolve())]+specs+['180'],capture_output=True,text=True,check=True,timeout=185).stdout.strip()
        assert out==f'ROUGH base={a} d={d} den={c} R={R} K={k} primes={count}',out
        print(out,flush=True)
        if args.independent_rough:
            out=subprocess.run([str(args.independent_rough.resolve())]+specs+[str(args.independent_seconds),str(args.workers)],capture_output=True,text=True,check=True,timeout=args.independent_seconds+5).stdout.strip()
            assert out==f'INDEPENDENT_ROUGH base={a} d={d} den={c} R={R} scanned={k}',out
            print(out,flush=True)
    x,y=xs; U=x*y
    assert gcd(x,y)==1 and s.D==U*prod(r) and tr['base']==s.X*U and tr['U']%U==0
    assert gcd(U,s.X*prod(r)*prod(dict(e)))==1 and L%U==0 and gcd(L//U,U)==1
    assert L*(R+1)**2>B
    print(f'CLOSED 42,10,46#16: floor 2379 with two prime lifts if Euler is inside; all-even forest floor {len(str(L0))-1} otherwise',flush=True)
    old=extra['forest18_baseline']; assert old['id']=='7x12:42,10,46#18' and old['closed']
    floor,_=v.verify_dual_forest(prim,base+[(P,18)],list(map(int,old['roots'])),[tuple(map(int,x)) for x in old['owners']],64,ab,old['id'])
    assert floor==old['floor']==2412
    print(f'REPLAYED old 42,10,46#18 floor {floor}; entire parent 42,10,46 closed',flush=True)


if __name__=='__main__':main()
