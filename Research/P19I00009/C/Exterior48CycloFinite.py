"""Finite GMP scan on freshly rebuilt short cyclotomic-parity windows."""
import argparse
import json
import subprocess
from pathlib import Path
import sys

C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
import Exterior48CycloReserve as CYCLO
import Exterior48ReserveFinite as FINITE


def run(only, use_10b=False):
    if use_10b:
        receipt=C/'Exterior48Cyclo10BReceipt.json'
        z=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(C/'Exterior48CycloReserve.py'),
              '--gmp-bound','10000000001','--compare',str(receipt)],text=True))
    else:
        z=CYCLO.run()
        assert z==json.loads((C/'Exterior48CycloReserveReceipt.json').read_bytes())
    full=[(j,v,int(a),int(b)) for j,v,a,b in z['windows']]
    assert only<={(j,v) for j,v,_,_ in full}
    return FINITE.run(22_000_000,full=full,only=only)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('pairs',nargs='+',help='j:v');p.add_argument('--compare',type=Path)
    p.add_argument('--10b',dest='use_10b',action='store_true')
    args=p.parse_args()
    z=run({tuple(map(int,s.split(':'))) for s in args.pairs},args.use_10b)
    if args.compare:assert json.loads(json.dumps(z))==json.loads(args.compare.read_bytes())
    print(json.dumps(z,indent=2))
