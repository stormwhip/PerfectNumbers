"""Compare replayed linear grid windows with the pinned historical frontier."""
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
if str(HERE) not in sys.path:
    sys.path.insert(0,str(HERE))
from Replay import BANDS, Q, P, S, prior, census


def main():
    old,pins=prior()
    data=json.loads((ROOT/'Research/ExactPricing2400/LinearPilot/GridQ578.json').read_bytes())
    short={tuple(t) for t in data['closed']}
    if len(short)!=data['delta'] or data['open']!=23881-len(short) or data['pins']!=pins or old&short:
        raise ValueError('inconsistent historical or matched-grid receipt')
    union=short.copy(); lines=[]
    for k,(lo,hi,n) in enumerate(BANDS,1):
        d=json.loads((HERE/f'Band{k}.json').read_bytes())
        cases=census(lo,hi)
        got=[tuple(row['ij']) for row in d['rows']]
        if (d['historicalHalfIndex']!=[lo,hi] or d['historicalNormalizedHashes']!=pins or
                (d['factor'],d['exponent'])!=(1,578) or got!=cases or len(got)!=n):
            raise ValueError(f'wrong complete domain in band {k}')
        if (old|union)&set(got):
            raise ValueError(f'double credit in band {k}')
        for row,(i,j) in zip(d['rows'],cases,strict=True):
            if row['status']!='excluded' or row['kmax']!=Q//(2*P**i*S**j):
                raise ValueError(f'wrong verdict or endpoint in band {k}')
        union.update(got)
        lines.append({'band':k,'windows':n,'kmaxSum':sum(row['kmax'] for row in d['rows']),
                      'fermatSurvivors':sum(row['fermat_survivors'] for row in d['rows'])})
    print(json.dumps(dict(short=len(short),wide=len(union)-len(short),closedNew=len(union),
                          open=23881-len(union),bands=lines),sort_keys=True))


if __name__=='__main__':main()
