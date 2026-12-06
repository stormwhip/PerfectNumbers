"""Exact next split of the single surviving 61^8 low double-square."""
import json,sys
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from AnchorDelta import assess,H,R,E,O,ROOT,SCOPE,exact_split
from AnchorFinal import TASKS

def work():
    _,_,fixed=H.K.setup(); reg=O.owner_registry()
    zz=json.loads(H.K.subprocess.check_output([sys.executable,'-I','-S','-B',str(H.HERE/'H6Parent.py'),'22','2']))
    assert zz['scope']==SCOPE
    p=878359;bs=(ROOT,903870199,1001839);s=SCOPE+[ROOT,8,903870199,2,1001839,2]
    rows={**dict(zz['rows']),ROOT:8,903870199:2,1001839:2}
    factors=(3,19,20047,p);assert R.C.sigma(1001839,2)==prod(factors)
    assert R.C.sigma(ROOT,8)%903870199==R.C.sigma(903870199,2)%1001839==0
    assert all(reg(q) for q in factors+TASKS[8][1])
    ax=exact_split(rows,p,E.split(rows,p));leaves=[]
    for e in ax['spectrum']:
        z=assess({**rows,p:e},s+[p,e],(*fixed,*TASKS[8][1],*factors,37,61));leaves.append(z)
        print(e,z['closed'],z.get('why',''),file=sys.stderr,flush=True)
    return dict(scope=s,closed=all(k['closed'] for k in leaves),split=ax,leaves=leaves,remaining=[q['scope'] for q in leaves if not q['closed']])

if __name__=='__main__':
    assert __debug__;print(json.dumps(work(),sort_keys=True))
