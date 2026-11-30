"""Display simultaneous published projections. Every count stays on its own axis/alpha."""
from pathlib import Path
import json,sys
H=Path(__file__).resolve().parent

def stats(f):
 rows=json.loads((H/f'ReserveGrid{f}.json').read_bytes())['remaining_by_alpha']; rem=set(tuple(x) for vs in rows.values() for x in vs); full=json.loads((H/'WholeGrid.json').read_bytes())['regions'];outside={tuple(x) for name in ('mass','fermat','order') for x in full['positive'][name]};assert not rem&outside
 base=json.loads((H/'RealAxis.json').read_bytes()); more_path=H/f'AxisReserve{f}.json';more=json.loads(more_path.read_bytes())['rows'] if more_path.exists() else {}
 out={}
 for t,z in base.items():
  for a,j in [('five',0),('nine',1)]:out[t,a]=[int(k) for k,v in z.items() if not v[j] and not more.get(t,{}).get(k,[False,False])[j]]
 totals=[int(t) for v in out.values() for t in v];print('positive: once/all-axesieve',27068-len(outside),'exact high ordered', sorted((int(a),len(v)) for a,v in rows.items()),'union',len(rem),'common with q-cut',len(rem&outside),'axes',out,'origin not excluded')
if __name__=='__main__':assert __debug__;stats(int(sys.argv[1]))
