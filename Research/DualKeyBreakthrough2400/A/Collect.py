"""Assemble previously verified packages only. Does not replace their arithmetic replay."""
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent

def calc(ix=None):
 src=json.loads((H/'BoostRows.json').read_bytes());piv=json.loads((H/'Rows.json').read_bytes());old={k+','+str(j) for k,v in src.items() for j in v['remain']};assert len(old)==655
 ix=ix or json.loads((H/'Boost2.json').read_bytes());seen=set();stages=[]
 def add(label,keys):
  kk=list(keys);assert len(kk)==len(set(kk)) and set(kk)<=old and not seen.intersection(kk),label;seen.update(kk);stages.append((label,len(kk),len(old-seen)))
 add('batch',ix['batch']['excluded'])
 for g in ('locals','splits','deep','fourths','extra_layers'):
  for name in ix.get(g,[]):add(name,json.loads((H/name).read_bytes())['rows'])
 out={tag:{'pivot':int(piv[tag]['pivot']),'j':[j for j in row['remain'] if tag+','+str(j) not in seen]} for tag,row in src.items() if row['remain']};assert len(out)==40;return out,stages
if __name__=='__main__':
 assert __debug__;out,s=calc();print(s);print('left',sum(len(v['j']) for v in out.values()),'over',sum(bool(v['j']) for v in out.values()),'rows')
 if '--save' in sys.argv:(H/'Residual.json').write_text(json.dumps(out,indent=1)+'\n')
 else:assert out==json.loads((H/'Residual.json').read_bytes())
