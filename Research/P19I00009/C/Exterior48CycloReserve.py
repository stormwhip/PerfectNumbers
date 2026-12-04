"""Cyclotomic progression strengthens the h48 parity reserve without factoring."""
import argparse
import json
import subprocess
from tempfile import TemporaryDirectory
from math import isqrt
from pathlib import Path
import sys

C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
import Exterior48Reserve as V


def progression_floor(z, base, index, bound, scan=None):
    if isqrt(z)**2==z:return 1
    # Neither the base nor the index prime can divide the peeled block.
    # A prime divisor p then has exact order index by Phi_index(base),
    # so p=1 mod index, and p is odd. Only test possible prime residues.
    ell=7 if index in (7,49) else 19
    assert index in (7,49,19) and z%ell!=0
    if index==49:
        phi=V.R.C.sigma(base,48)//V.R.C.sigma(base,6)
    else:
        phi=V.R.C.sigma(base,index-1)
    assert phi%z==0
    if scan is not None:return scan(z,2*index,bound)
    for a in range(2*index+1,bound,2*index):
        if z%a==0 and V.R.C.valuation(z,a)%2:return a
    return bound


def run(bound=100_000_001, *, scan=None):
    X,D,_,_,_,ordinary,_,_=V.data()
    z=V.cols(json.loads((C/'Exterior48ReserveReceipt.json').read_bytes())['with_parity'])
    prior=json.loads((C/'Exterior48ReserveFiniteReceipt.json').read_bytes())
    dead={tuple(k) for k in prior['exclusions']}
    assert len(dead)==16 and dead<z.keys()
    z={k:v for k,v in z.items() if k not in dead}
    parts=V.blocks(ordinary,D)
    factors=[progression_floor(Z,p,i,bound,scan) for Z,p,i in zip(parts,(V.T,V.S,V.S),(19,7,49))]
    if bound==100_000_001:assert factors==[bound,1,bound]
    else:assert all(v==1 or v>=100_000_001 for v in factors)
    w=V.project(z,parity_bounds=factors)
    return {'prior':len(z),**w}

if __name__=='__main__':
    assert __debug__
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--gmp-bound',type=int);p.add_argument('--compare',type=Path);a=p.parse_args()
    if a.gmp_bound is None:z=run()
    else:
        assert 100_000_001<=a.gmp_bound<=10_000_000_001
        with TemporaryDirectory(prefix='h48-cyclo-parity-') as tmp:
            exe=Path(tmp)/'parity'
            subprocess.run(['g++','-std=c++17','-O2','-Wall','-Wextra',str(C/'Exterior48Parity.cpp'),'-lgmpxx','-lgmp','-o',str(exe)],check=True)
            def scan(block,step,bound):
                row=subprocess.check_output([str(exe)],input=f'{block} {step} {bound}\n',text=True)
                actual,n,divs,result=map(int,row.split())
                assert actual==step and 0<=divs<=n and 0<result<=bound
                assert n==len(range(step+1,result,step))+(result<bound)
                return result
            z=run(a.gmp_bound,scan=scan)
    if a.compare:assert z==json.loads(a.compare.read_bytes())
    print(json.dumps(z,indent=2))
