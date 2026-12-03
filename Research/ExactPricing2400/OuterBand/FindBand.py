"""Discovery helper; the replay needs neither SymPy nor these processes."""
from concurrent.futures import ProcessPoolExecutor
import gzip
import json
from pathlib import Path
import sys
from time import monotonic

from VerifyBand import LOW, HIGH, WIDTH, need, scope
from Find import direct_roots, strict, extend


def find_band(pair):
    lo,hi=pair
    start=monotonic(); d=scope(lo,hi); hits={}; misses={}; ds=0
    for q,c in d.items():
        rr=direct_roots(q,None)
        if strict(q,c,rr):
            hits[str(q)]=rr; ds+=1
        else:
            more=extend(q,c,rr)
            if more is None: misses[str(q)]=rr
            else: hits[str(q)]=more
    print(lo,hi,len(d),ds,len(hits)-ds,len(misses),round(monotonic()-start,2),flush=True)
    target=Path(sys.argv[1]); target.mkdir(parents=True,exist_ok=True)
    rec={'lo':lo,'hi':hi,'witnesses':hits}
    name=f'Band{lo:09d}.json.gz' if not misses else f'Partial{lo:09d}.json.gz'
    (target/name).write_bytes(gzip.compress(json.dumps(rec,separators=(',',':'),sort_keys=True).encode(),mtime=0))
    if misses:
        (target/f'Open{lo:09d}.json').write_text(json.dumps(misses),encoding='ascii')
    return not misses


if __name__=='__main__':
    lo,hi,p=map(int,sys.argv[2:5]); need(LOW<=lo<hi<=HIGH,'invalid input band')
    with ProcessPoolExecutor(p) as workers:
        ok=list(workers.map(find_band,((a,min(hi,a+WIDTH)) for a in range(lo,hi,WIDTH))))
    if not all(ok): raise SystemExit(3)
