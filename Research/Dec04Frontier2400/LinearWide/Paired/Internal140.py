"""Immutable all-position internal Euler exclusion at K140; no later exterior lemma."""
import sys,json,gzip,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from NetGrid import project,original_block,near
from Positions import verify as anchor_verify,path as anchor_path,require
from PacketList import rows
from Bounded import verify as restricted_verify,path as bounded_path

def verify():
    for name,h in [('Internal140List.json','39804079c361ebab540001870262c9e6a9cec55a63c01987f6e9be87e0de5cf3'),('Internal140Receipt.json','b333323116650e3009f9c5148129a1df1b798a40b5a716701588207eb011f4b8')]:
        require(hashlib.sha256((HERE/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==h,'immutable internal packet changed')
    archive=json.loads((HERE/'Internal140Receipt.json').read_bytes());near();z=project(140,rebated=True)
    live={k:{(i,j) for i in range(269) for j in range(102) if original_block(k,i,j)} for k in ('A','C')}
    require([len(live[k]) for k in ('A','C')]==[30,958],'original block region')
    for k,i,j in (('A',0,29),('C',0,26),('C',0,27),('C',62,0)):
        rec=json.loads(gzip.decompress(anchor_path((k,i,j)).read_bytes()));require(rec[:3]==[k,i,j] and anchor_verify(rec)>0,'anchor');live[k]-={(a,b) for a,b in live[k] if a>=i and b>=j}
    for k in live:live[k]-=set(map(tuple,z['large_'+k]))
    actual=[]
    for f,rec in rows('Internal140List.json'):
        K,k,i,j=rec[:4];require(K<=140 and f==bounded_path(K,k,i,j),'wrong location');n=restricted_verify(rec);take=(i,j) in live[k];actual.append([K,k,i,j,n,take]);live[k].discard((i,j))
    require(not any(live.values()) and actual==archive['bounded'] and archive['internal_remaining_counts']=={'A':0,'C':0},'internal residual not empty');return len(actual),sum(r[-1] for r in actual)
if __name__=='__main__':sys.set_int_max_str_digits(0);print('PASS frozen internal A=C=0',verify())
