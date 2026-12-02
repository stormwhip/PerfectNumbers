"""Cold replay of complete k-width bands beneath the historical order floor."""
import argparse
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from functools import partial
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from LowerShort import FLOOR, P, Q, S, need, preconditions
from OrderProof import check

BANDS=((8004,25000,22),(25001,80000,17),(80001,250000,21))
PINS={25000:'f4e8abe4caf0a138e2f7afe9b6b25f2028eee2387ebd54e1feb446a0d9052735',
      80000:'56f7049a2f8a97486d27699ade57154c1546868c5e89263355d438b66dea6ac0',
      250000:'70d0ae08843a64b7565c0585997faeb2a160c88abc59f2c8de787b6ba223b8fe'}


def receipt(hi):
    raw=(HERE/f'Lower550-{hi}.json').read_bytes().replace(b'\r\n',b'\n')
    need(sha256(raw).hexdigest()==PINS[hi],'wrong lower-band packet')
    return json.loads(raw)


def candidates(lo,hi):
    return [(i,j) for i in range(1,269) for j in range(1,102)
            if FLOOR<=2*(m:=P**i*S**j)-1<Q and lo<=Q//(2*m)<=hi]


def replay(band,workers,binary):
    preconditions()
    lo,hi,n=BANDS[band-1]
    todo=candidates(lo,hi)
    need(len(todo)==n,'changed integer census')
    pool=ProcessPoolExecutor if binary is None else ThreadPoolExecutor
    with pool(max_workers=workers) as ex:
        rows=list(ex.map(partial(check,binary=binary,Q=Q),todo))
    return dict(low=lo,high=hi,strict_exp=550,rows=rows)


def main():
    need(__debug__,'Assertions required')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--band',type=int,required=True,choices=range(1,len(BANDS)+1))
    p.add_argument('--workers',type=int,default=3,choices=range(1,9))
    p.add_argument('--cpp-prefilter',type=Path)
    a=p.parse_args()
    pin=receipt(BANDS[a.band-1][1])
    proof=replay(a.band,a.workers,None if a.cpp_prefilter is None else str(a.cpp_prefilter.resolve(strict=True)))
    need(proof==pin,'exact window replay differs from receipt')
    print('PASS',a.band,len(proof['rows']),sum(r['fermat_survivors'] for r in proof['rows']))


if __name__=='__main__':
    main()
