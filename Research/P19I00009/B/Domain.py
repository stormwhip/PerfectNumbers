"""Reconstruct the inherited f=12 cover and classify exact initial demand."""
from functools import cache
import json
from math import prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FROZEN = ROOT / 'Research/Dec04Frontier2400'
LEAD = FROZEN / 'Root1930/LeadCells'
sys.path[:0] = [str(LEAD), str(FROZEN / 'PairedAudit')]
import Frontier
import ExactState as E
from BigPrime import prime64, PrimeRegistry

R, O = E.R, E.O
F, S = 12, R.SECOND[12]
BASE = (17970716453, 854308671269)
STRIPPED = (46, 80, 82, 96, 100, 102, 112)

@cache
def registry(extra=()):
    table = {}
    paths = [R.HERE / 'Registry.json', LEAD / 'OwnerPrimes.json', *sorted(LEAD.glob('SplitPrimes*.json')), *extra]
    for p in paths:
        for n, chain in json.loads(p.read_bytes())['ecpp'].items():
            if n not in table:
                table[n] = chain
    @cache
    def prime(n):
        return prime64(n) if n < 2**64 else str(n) in table and PrimeRegistry({str(n):table[str(n)]})(n)
    return prime

@cache
def heights():
    assert __debug__
    raw = (R.HERE / 'Receipt.jsonl').read_bytes().replace(b'\r\n', b'\n')
    old = json.loads(raw.splitlines()[-1])['open_seconds']['12']
    r = tuple(sorted(set(old)-set(STRIPPED)))
    assert len(old) == 39 and set(STRIPPED) <= set(old)
    before, tail = R.kids([(19,30),(R.T,F)],S)
    assert len(before)==70 and tail==283 and registry()(R.T) and registry()(S)
    parse=lambda ss:{int(k.split('_')[1]) for k in ss if k.startswith('12_')}
    flash=R.pinned('FlashOvernight2400/Keys1930/Coverage.json')
    live=set(before)-parse(flash['closed'])
    assert live==parse(flash['open'])
    for p in ['Certificates.json','GrowthCertsV2.json']:
        d=R.pinned('Dec02Frontier2400/NineteenDomains/'+p)['30']
        closed=parse(d['cells'])
        assert closed<=live
        live-=closed
        assert live==parse(d['remaining'])
    base={int(p.stem.split('_')[1]) for p in (R.HERE/'Certificates').glob('F12_*.v22')}
    assert base<=live and len(base)==7
    live-=base
    removed_by_kind = {*Frontier.PRICES[12], *Frontier.TREES[12], 80, 82, 96}
    assert set(old)==live and set(STRIPPED)==removed_by_kind
    assert set(r)==live-removed_by_kind and len(r)==32
    return r

def seed(h):
    assert h in heights()
    return {19:30, R.T:F, S:h}

def spectrum(h, hints=()):
    rows = seed(h)
    O.owner_registry = registry
    X, out, D = E.state(rows)
    factors = tuple((p,R.C.valuation(D,p)) for p in sorted({*BASE,*O.primes(3000),*hints}) if D%p==0 and registry()(p))
    assert all(dict(factors).get(p, 0) > 0 for p in BASE)
    odd = tuple(p for p,c in factors if c%2)
    raw = X*D*prod(odd)
    one = max([1, *(p for p in odd if p%4==1)])
    d = lambda x:len(str(x))-1
    return dict(h=h, index=h+1, index_prime=prime64(h+1), gaps=[rows[p]-R.C.valuation(out,p) for p in (R.T,S)],
                demand_floor=d(X*D), ordinary_complete_floor=d(raw), arbitrary_euler_floor=d(raw//one),
                owner_count=len(factors), odd_owner_count=len(odd), owners=factors,
                residual_cofactor_floor=d(D//prod(p**c for p,c in factors)))

if __name__=='__main__':
    for h in heights():
        print(json.dumps(spectrum(h)), flush=True)
