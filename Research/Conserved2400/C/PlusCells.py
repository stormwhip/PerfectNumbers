"""Retest the validated graph with a norm-one order certificate only when the rooted graph can reach its extra child."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Batch import *
from Plus import BIG,Z

def cells():
 # Z is allowed a root or deeper activation; search ALL current cells, even those without this actual root.
 ds=json.loads((H/'LayerRank.json').read_bytes());out={}
 for n in state_rows():
  if ds[n][-1]:continue
  rows,T=state_rows()[n];st=C.State(rows);rs,ed=graph(st,*inputs('plus')[:2],T)
  if BIG not in rs and not any(a==BIG for a,b in ed):continue
  w,c=batch(n,rich='plus');out[n]=[len(str(w))-1,c,w>B];print(n,out[n],flush=True) if w>B else None
 return out
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);d=cells();(H/'PlusRank.json').write_text(json.dumps(d));print('checked',len(d),'new',sum(v[-1] for v in d.values()))
