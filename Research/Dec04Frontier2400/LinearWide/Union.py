"""Compare replayed linear grid windows with the pinned historical frontier."""
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0,str(HERE))
from Replay import BANDS, EXPONENTS, FACTORS, P, S, prior, census


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--short',type=int,choices=(550,559,565),default=559)
    args=parser.parse_args()
    old,pins=prior()
    short=set()
    short_counts={}
    for threshold in (args.short,):
        data=json.loads((ROOT/f'Research/ExactPricing2400/LinearPilot/GridQ{threshold}.json').read_bytes())
        if data['new']!=f'1*10^{threshold}' or data['old']!='13*10^580' or data['matched_limit']!=4001:
            raise ValueError('wrong matched-grid comparison')
        candidates={tuple(t) for t in data['closed']}
        if len(candidates)!=data['delta'] or data['open']!=23881-len(candidates) or data['pins']!=pins or old&candidates:
            raise ValueError('inconsistent historical or matched-grid receipt')
        short_counts[threshold]=len(candidates)
        short.update(candidates)
    wide=set(); lines=[]
    for k,((lo,hi,n),e,f) in enumerate(zip(BANDS,EXPONENTS,FACTORS,strict=True),1):
        Q=f*10**e
        d=json.loads((HERE/f'Band{k}.json').read_bytes())
        cases=census(lo,hi,Q)
        got=[tuple(row['ij']) for row in d['rows']]
        if (d['historicalHalfIndex']!=[lo,hi] or d['historicalNormalizedHashes']!=pins or
                (d['factor'],d['exponent'])!=(f,e) or got!=cases or len(got)!=n):
            raise ValueError(f'wrong complete domain in band {k}')
        if (old|wide)&set(got):
            raise ValueError(f'double credit in band {k}')
        for row,(i,j) in zip(d['rows'],cases,strict=True):
            if row['status']!='excluded' or row['kmax']!=Q//(2*P**i*S**j):
                raise ValueError(f'wrong verdict or endpoint in band {k}')
        if k>=15:
            if not set(got)<=short:
                raise ValueError('withdrawn A-only threshold cannot add independent credit')
        wide.update(got)
        lines.append({'band':k,'windows':n,'kmaxSum':sum(row['kmax'] for row in d['rows']),
                      'fermatSurvivors':sum(row['fermat_survivors'] for row in d['rows'])})
    union=short|wide
    lower=set()
    if args.short==550:
        new=json.loads((HERE/'LowerShort550.json').read_bytes())
        lower={tuple(t) for t in new['closed']}
        assert new['strict_exp']==550 and len(lower)==len(new['closed'])==157 and not new['unresolved']
        from LowerBands import BANDS as LOWER_BANDS,candidates as low_candidates,receipt
        for lo, hi, n in LOWER_BANDS:
            packet=receipt(hi)
            rows=packet['rows']
            got=[tuple(r['ij']) for r in rows]
            assert (packet['strict_exp'],packet['low'],packet['high'])==(550,lo,hi)
            assert len(got)==n and got==low_candidates(lo,hi) and not lower&set(got)
            assert all(r['status']=='excluded' and r['kmax']==10**550//(2*P**i*S**j)
                       for (i,j),r in zip(got,rows,strict=True))
            lower.update(got)
        assert not lower&(old|union)
        assert all(2*P**i*S**j-1<10**550 for i,j in lower)
        union|=lower
    print(json.dumps(dict(short=len(short),wide=len(wide),overlap=len(short&wide),lower=len(lower),closedNew=len(union),
                          open=23881-len(union),shortByThreshold=short_counts,bands=lines),sort_keys=True))


if __name__=='__main__':main()
