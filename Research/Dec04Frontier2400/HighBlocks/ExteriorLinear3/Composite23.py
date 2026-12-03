"""Cold exact elimination of all composite lengths h+1 at q >= 10^23."""
import json,sys
from math import gcd
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from Cofactor import BAN,caps
from Tail import prime64,windows


def main():
    assert __debug__
    Q=10**23
    pairs=[(h,d,cap) for h,d,cap in caps()[0] if cap>=Q]
    assert pairs==[(24,25,332526110902432119900001)]
    positions=[(h,d,lo,hi) for h,d,lo,hi in windows(Q) if not prime64(h+1)]
    assert positions==[(24,25,15,16)]
    assert not any(prime64(r) and gcd(r,BAN)==1 for h,d,lo,hi in positions for r in range(lo,hi+1))
    print(json.dumps(dict(lower=Q,remaining_geometry=positions,admissible_composite_lengths=0),sort_keys=True))

if __name__=='__main__':main()
