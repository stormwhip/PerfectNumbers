"""Verify only completed, named cells on a given remaining first. Print disjoint residual."""
import sys,json,argparse
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(R/'Research/Key11x6'));import Verify as V
if not __debug__:raise SystemExit('requires assertions')
V.bind(R);p=argparse.ArgumentParser();p.add_argument('files',nargs='+',type=Path);a=p.parse_args();fs,_=V.independent_dom([(11,6)],45319,(),())
for src in a.files:
 d=json.loads(src.read_bytes());f=d['f'];assert f in fs and src.stem==f'Upper{f}';r=d['pivot'];rows=[(11,6),(45319,f)];dom,tail=V.independent_dom(rows,r,(),());assert d['domain']==dom and d['tail']==tail;ck=V.Verify({},d['ecpp']);assert ck.prim.prime(r);wins={int(k):v for k,v in d['cases'].items()};assert set(wins)<=set(dom) and len(wins)==len(d['cases']);
 for k,c in sorted(wins.items()):print('verified',f,k,ck.verify(rows+[(r,k)],(),(),c),flush=True)
 print('f/pivot/tail',f,r,tail,'remaining',sorted(set(dom)-wins.keys()),flush=True)
