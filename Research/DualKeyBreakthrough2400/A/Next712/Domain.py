"""Frozen remaining (7,12) exact rows, including missing-three zero branch. Does not multiply the vQ=12 and vQ=42 partitions."""
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent));from Local import *
from Seven12 import prefix as seven
from SingleVerify import verify

def space():
 d=verify();eh=H.parents[1]/'Conserved2400/E';d[6]=sorted(set(d[6])-set(json.loads((eh/'CertifiedRest.json').read_bytes())['712'])-set(map(int,json.loads((eh/'LastSingle.json').read_bytes()))));assert tuple(map(len,(d[2],d[6],d[10])))==(355,10,140)
 a={f'12,2,{j}':seven(12,2,j) for j in (2,6,8,12,20,28,66,78)};a.update({f'42,{j},{v}':seven(42,j,0)+([(3,v)] if v else []) for j in (2,6,10) for v in ([0] if j==2 else [])+d[j]});assert len(a)==514;return a
if __name__=='__main__':print('true outer rows',len(space()))
