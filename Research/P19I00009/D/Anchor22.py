"""Disjoint emitter price on the frozen a22/47^2 original tuple."""
import argparse,hashlib,json,sys
from fractions import Fraction
from math import gcd,prod
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ExteriorH6 as H


def main():
    assert __debug__; sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser();p.add_argument('--windows',action='store_true');p.add_argument('--check',action='store_true'); a=p.parse_args()
    frozen=(H.R.HERE/'Paired/H6Overlay2Receipt.json').read_bytes(); z=json.loads(frozen)
    assert hashlib.sha256(frozen.replace(b'\r\n',b'\n')).hexdigest()=='7ef8acefe560dc58635a8385ab84fca185c00390e004154c074d2809cb706390'
    assert z['remaining']['22']==[47,[2,4,6,8,10,12,16]]
    H.ROWS.pop(H.P);H.ROWS.pop(137);H.ROWS[H.A]=22;H.ROWS[47]=2;H.TARGETS=(H.S,H.A,H.T)
    old,new,inter,gaps,costs,raw,ref,old_inter,tests=H.upper_windows(())
    z=dict(old=len(old),new=len(new),internals=sum(map(len,inter.values())),old_internals=old_inter,high_floor=len(str(int(raw/ref)))-1,owners=list(costs),gaps=list(gaps),largest=max((b for a,b in new.values()),default=0),windows=[[list(ix),str(lo),str(hi)] for ix,(lo,hi) in new.items()])
    if a.check:assert z==json.loads(Path(__file__).with_name('Anchor22Receipt.json').read_bytes())
    if not a.windows:z.pop('windows')
    print(json.dumps(z))

if __name__=='__main__':main()
