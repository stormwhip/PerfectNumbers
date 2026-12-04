"""Bounded discovery for the receiver-19 pricing variant (proof checker: RamifiedPrice)."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from DiscoverInert import BASELINE,H6,H6_I
from RamifiedPrice import *


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('queries',nargs='+',help='scope f:h[:a:b[:i]]')
    p.add_argument('--registry',type=Path,action='append',default=[])
    p.add_argument('--all-large',action='store_true')
    p.add_argument('--owner',type=int,action='append',default=[])
    a=p.parse_args(); pool=[load_registry(R1930/'Registry.json'),*(load_registry(path) for path in a.registry)]
    @cache
    def reg(r):return any(fn(r) for fn in pool)
    for q in a.queries:
        coord=tuple(map(int,q.split(':')));rr=scope(*coord);X,_,out,D,_=arithmetic(rr)
        v=sorted((p for p,e in rr.items() if p!=19 and vp(out,p)<e),key=lambda p:p**(rr[p]-vp(out,p)),reverse=True)
        ts=([19] if vp(out,19)<30 else [])+(v if a.all_large else v[:2]);b,kind=priced(rr,ts,sorted(set(a.owner)&{s for s in a.owner if D%s==0}),reg,coord[:2]==(2,6))
        print(json.dumps({'scope':coord,'targets':list(map(str,ts)),'closed':b>BOUND,'floor10':len(str(int(b)))-1,'worst':kind}),flush=True)

if __name__=='__main__':main()
