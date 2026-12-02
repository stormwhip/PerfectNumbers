"""Replay explicitly supplied complete first-fiber forest packets; reject scope substitutions."""
from pathlib import Path
import argparse,sys,json
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(R/'Research/Key11x6'));import Verify as V
if not __debug__:raise SystemExit('requires assertions')
V.bind(R);p=argparse.ArgumentParser();p.add_argument('firsts',nargs='+',type=int);a=p.parse_args();assert len(set(a.firsts))==len(a.firsts);fs,_=V.independent_dom([(11,6)],45319,(),());completed=[]
for f in a.firsts:
 assert f in fs;d=json.loads((H/f'First{f}.json').read_bytes());rows=[(11,6),(45319,f)];assert d['rows']==list(map(list,rows));ck=V.Verify({},d['ecpp']);assert d['proof']['method']=='forest';result=ck.verify(rows,(),(),d['proof']);print('first',f,result,'edges',len(d['proof']['owners']),flush=True);completed.append(f)
assert completed==a.firsts;print('complete',completed)
