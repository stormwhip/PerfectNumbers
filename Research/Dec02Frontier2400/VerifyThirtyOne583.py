"""Exact 583 cutoff: source-refined kernel, analytic return, and wider CRT."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from VerifyThirtyOne import check_bin, v
from ReverseJoin31 import join
from Analytic31 import prove as analytic
from Synthetic31 import prove as synthetic

WIDE = {(269,14,1),(269,17,2),(269,23,1)}
SIZE = 10**583
HERE = Path(__file__).resolve().parent


def ordinary(item):
    key,U=item
    if key in WIDE:
        v.census_squarefree_upgraded(SIZE)
        from PowerCofactor import A,R,P
        result=join(A,269,key[2],key[1],R,U,P,list_cap=16_000_000,cost_cap=150_000_000)
        if not result['excluded']:
            raise ValueError(f'Unresolved wide CRT window {key}: {result}')
        return dict(key=list(key),upper=str(U),method='expanded-crt',result=result)
    return check_bin(item)


def main():
    if not __debug__:
        raise SystemExit('Proof verification requires assertions; do not run with -O')
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scanner',type=Path,required=True)
    p.add_argument('--workers',type=int,choices=range(1,7),default=4)
    p.add_argument('--record',type=Path)
    a=p.parse_args()
    bins=v.census_squarefree_upgraded(SIZE)
    special={(269,11,1),(269,2,1)}
    assert special <= bins.keys()
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        rows=list(ex.map(ordinary,((k,u) for k,u in sorted(bins.items()) if k not in special)))
    ret=analytic()
    syn=synthetic(a.scanner.resolve())
    if not syn['all_excluded']:
        raise ValueError(f'Synthetic cofactor bin remains open: {syn}')
    grid=v.verify_whole_grid(583,workers=a.workers)
    del grid['seconds']
    report=dict(cutoff_exponent=583,conditional=True,ordinary=rows,
                analytic=ret,synthetic=syn,grid=grid)
    report=json.loads(json.dumps(report))
    if a.record:
        with a.record.open('x',encoding='utf-8') as fp:
            json.dump(report,fp,indent=2,sort_keys=True);fp.write('\n')
    elif report!=json.loads((HERE/'ThirtyOne583Coverage.json').read_bytes()):
        raise ValueError('Published 583 arithmetic receipt mismatch')
    print(f'PASS {len(bins)} exact windows; conditionally q < 10^583',flush=True)

if __name__=='__main__':main()
