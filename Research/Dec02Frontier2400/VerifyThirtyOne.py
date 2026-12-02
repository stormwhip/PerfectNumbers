"""Recompute the conditional 31,268 cutoff and grid with exact integer arithmetic."""
import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from ReverseJoin31 import join
FROZEN = ROOT / 'Research/GeminiMorning2400/Key31x268'
sys.path.insert(0, str(FROZEN))
import Verify31x268 as v

REVERSED = {(269,31,2)}
WIDE = {(269,2,1),(269,11,2),(269,14,1),(269,23,1),(269,25,2)}


def check_bin(item):
    key,U = item
    ell,c,a = key
    from PowerCofactor import A,C,R,P,root
    Z = {269:A,103:C}[ell]
    if key in REVERSED:
        lower = v.ceil_iroot((Z + U**a - 1)//U**a,c)
        upper = root(Z//R**a,c)
        method = 'emitter'
        result = join(Z,ell,c,a,lower,upper,P)
    elif key in WIDE:
        method = 'wide-cofactor'
        result = join(Z,ell,a,c,R,U,P,cost_cap=150_000_000)
    else:
        method = 'frozen-cofactor'
        result = v._bin_worker((*key,U))[-1]
        result['excluded'] = not result.get('undecided', False)
    if not result['excluded']:
        raise ValueError(f'Unresolved bin {key}: {result}')
    return dict(key=list(key),upper=str(U),method=method,result=result)


def main():
    if not __debug__:
        raise SystemExit('Cannot verify with python -O')
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,choices=range(1,9),default=4)
    ap.add_argument('--record',type=Path,help='Write a computed receipt; never replaces existing files')
    args = ap.parse_args()
    sys.set_int_max_str_digits(0)
    deps = [FROZEN/'Verify31x268.py', *(v.FROZEN_TH / name for name in
            ('PowerCofactor.py','CofactorJoin.py','OrderSlit.py'))]
    fingerprints = {str(p.relative_to(ROOT).as_posix()):sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest() for p in deps}
    bins = v.census_squarefree_upgraded(10**584)
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        checks = list(pool.map(check_bin, sorted(bins.items())))
    print(f'PASS {len(checks)} exact cofactor-power bins',flush=True)
    grid = v.verify_whole_grid(584,workers=args.workers)
    del grid['seconds']
    out = dict(status='VERIFIED_CONDITIONAL', baseline='b432094fc9f9811f2a35c4e36bad1884f19ba519',
               cutoff_exponent=584, historical_files=fingerprints, bins=checks,grid=grid)
    if args.record:
        with args.record.open('x',encoding='utf-8') as f:
            json.dump(out,f,indent=2,sort_keys=True); f.write('\n')
    elif out != json.loads((HERE/'ThirtyOneCoverage.json').read_bytes()):
        raise ValueError('Published coverage receipt does not match exact enumeration')
    print('PASS conditional Q < 10^584 and remaining grid',flush=True)

if __name__ == '__main__':
    main()
