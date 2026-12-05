"""Release entry point: report a key only on a fresh whole-domain cold replay."""
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from AssistedEleven import compose,invoke


def prove(workers):
    if not __debug__:
        raise ValueError('do not use -O')
    r=compose([],[],workers)
    canonical=list(range(2,87,2))
    parent=HERE.parents[1]/'Dec04Frontier2400'/'Root724'/'Replay.py'
    d=invoke(parent,'--domain-only')
    if d!={'key':[7,24],'pivot':31280679788951,'domain':canonical,'bare_tail':176}:
        raise ValueError('canonical first-axis inventory differs')
    if (r['key']!=[7,24] or r['bound_exponent']!=2400 or r['forbidden']!=[19]
            or r['complete']!=canonical or r['remaining'] or not r['canonical_key_proved']
            or any(not v['whole_first'] or v['open_paths'] for v in r['fibres'].values())
            or r['autonomous'] or r['shards_claimed'] or r['ledger_changed']):
        raise ValueError(f"no release: canonical domain or scope not discharged; remaining={r['remaining']}")
    return {**r,'first_prime':d['pivot'],'first_domain':d['domain'],'first_bare_tail':d['bare_tail']}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workers',type=int,default=8,choices=range(1,9))
    a=p.parse_args()
    print(json.dumps(prove(a.workers),indent=2))
