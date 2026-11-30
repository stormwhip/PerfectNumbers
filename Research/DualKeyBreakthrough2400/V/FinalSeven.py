"""Independent exact set difference into the authoritative named-pivot ledger; arithmetic acceptance separate."""
from pathlib import Path
from collections import Counter
import json
H=Path(__file__).resolve().parents[1]/'A'
def read(n):return json.loads((H/n).read_bytes())
def run():
 base=read('BoostRows.json');pivs=read('Rows.json');ix=read('Boost2.json');data=read('Residual.json');s={(k,int(j)) for k,v in base.items() for j in v['remain']};assert len(s)==655;vset=set(s)
 for path in [None]+[x for section in ('locals','splits','deep','fourths','extra_layers') for x in ix.get(section,[])]:
  raws=ix['batch']['excluded'] if path is None else read(path)['rows']; cut={(k.rsplit(',',1)[0],int(k.rsplit(',',1)[1])) for k in raws};assert len(raws)==len(cut) and cut<=vset;vset-=cut
 assert set(data)=={k for k,v in base.items() if v['remain']} and len(data)==40;assert all(v['pivot']==int(pivs[k]['pivot']) and len(set(v['j']))==len(v['j']) for k,v in data.items());got={(k,j) for k,v in data.items() for j in v['j']};assert got==vset;print('rows declared/nonempty',len(data),len(set(k for k,j in got)),'total',len(got),'per first',sorted(Counter(int(k.split(',')[0]) for k,j in got).items()))
if __name__=='__main__':run()
