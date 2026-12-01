#!/usr/bin/env python3
"""Replay new 42,2,96#4 exclusion; whole parent depends on the old #2 proof."""
from argparse import ArgumentParser
from math import gcd,prod
from pathlib import Path
import json,sys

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
    ap.add_argument('--sibling-proof',type=Path,default=HERE/'Parent96Baseline2.json',help='already closed #2 split certificate; bundled by default')
    args=ap.parse_args()
    if args.repo is None or not (args.repo/MARK).is_file():ap.error('--repo must select the frozen repository checkout')
    mod=(args.repo/MARK).resolve(); sys.path.insert(0,str(mod.parent)); import Verify7x12 as v
    B=10**2400; P=48845962828028421155731228333; parent='42,2,96'; A=16148168401
    assert json.loads((mod.parent/'Residual4.json').read_bytes())['remaining'][parent]=={'pivot':P,'exponents':[2,4]}
    base=v.space()[parent]; assert base==[(7,12),(A,42),(173,2),(3,96)]
    rows=base+[(P,4)]; Q=v.sigma(P,4)
    extra=json.loads((HERE/'Parent96.json').read_bytes()); bank=json.loads((mod.parent/'Certs/PrimeBank7x12.json').read_bytes())
    prim=v.IndepPrimes(bank['ecpp']|extra['ecpp'],bank['pocklington'],v.K712.prime_checker())
    for n in sorted(map(int,extra['pocklington'])):
        info=extra['pocklington'][str(n)]; fs=[tuple(map(int,x)) for x in info['factors']]
        assert len(fs)==len(dict(fs)) and all(1<q<n and k>=1 and prim.prime(q) for q,k in fs)
        F=prod(q**k for q,k in fs); assert F*F>n and (n-1)%F==0
        for q,_ in fs:
            a=int(info['witness'][str(q)])
            assert 1<a<n and pow(a,n-1,n)==1 and gcd(pow(a,(n-1)//q,n)-1,n)==1
        prim.ok.add(n)
    assert all(prim.prime(q) and f%2==0 for q,f in rows) and prim.prime(Q) and Q%4==1

    def forest(state_rows,cert):
        assert cert['tag']==parent+'#4'; ab=tuple(cert['absent']); assert ab==(5,)
        v.assert_abundancy_ban712(state_rows,ab)
        s=v.IndepState(state_rows,absent=ab); t=v.C.State(state_rows,absent=ab)
        assert not s.conflict and not t.conflict and s.D==t.D and s.base==t.base
        r,e,h=cert['roots'],cert['owners'],cert['head']; e=[tuple(x) for x in e]
        assert v.validate_shape_indep(s,r,e,h) and all(prim.prime(q) for q in r+list(dict(e)))
        v.C.validate_forest(t,r,e,h,prim.prime)
        trace={}; L=v.forest_lower_indep(s,r,dict(e),h,record=trace)
        assert L==v.C.Forest(t,r,e,h).lower()[0]==int(cert['bound'])
        assert len(str(L))-1==cert['floor']
        return L, s, trace

    fs=extra['forests']; assert set(fs)=={'aux','one','two'}
    L,s,tr=forest(rows,fs['aux']); assert fs['aux']['floor']==2146
    assert Q not in fs['aux']['roots']+list(dict(fs['aux']['owners']))
    assert s.D%Q==0 and s.D%(Q**2)!=0 and tr['U']%Q==0 and tr['base']%Q==0
    assert L%Q==0 and gcd(L//Q,Q)==1
    # Unique Euler exponent is 1 mod 4, so v=3 cannot occur.
    assert L//Q*Q**4>B
    print(f'Q tail: auxiliary floor 2146 excludes all v>=4; v=3 is neither even nor 1 mod 4, Q={Q}',flush=True)
    for k,n,w in [(1,'one',2408),(2,'two',2630)]:
        L,s,tr=forest(rows+[(Q,k)],fs[n]); assert L>B and fs[n]['floor']==w
        print(f'Q exact v={k} excluded, dual engine floor {w}',flush=True)
    print('CLOSED 42,2,96#4; frozen parent domain is exactly [2,4]',flush=True)
    packet=json.loads(args.sibling_proof.read_bytes())
    if 'verified' in packet:packet=packet['verified']['7x12:42,2,96#2']['proof']
    v.verify_split_712(prim,base+[(P,2)],packet,'r','cells','already closed 42,2,96#2')
    print('REPLAYED old 42,2,96#2; entire parent 42,2,96 closed',flush=True)


if __name__=='__main__':main()
