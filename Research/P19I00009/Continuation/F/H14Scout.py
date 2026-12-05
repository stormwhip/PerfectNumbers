"""Immediate exact h14 support/abundance scout before expensive role work."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H14 import setup,P,Q,F,G,E,R
from H22 import abundant


def cheap(rows,hints):
    a,ns=abundant(rows,hints)
    if a>2:return dict(closed=True,why='abundance')
    es={r:E.split(rows,r) for r in ns};no=[r for r,i in es.items() if not i];oe=[r for r,i in es.items() if i and all(k%2 for k in i)]
    if no or len(oe)+sum(e%2 for e in rows.values())>1:return dict(closed=True,why='mandatory',empty=no,forced_euler=oe)
    q=es.get(max(ns),[]) if ns else []
    return dict(closed=False,abundance=float(a),max_owner=max(ns) if ns else None,max_spectrum=q)

if __name__=='__main__':
    p,s,c,b=setup()
    for e in s['spectrum']:print(json.dumps(dict(scope=[12,14,P,e],**cheap({**p,P:e},(*F,*G)))),flush=True)
    for e in b['spectrum']:print(json.dumps(dict(scope=[12,14,P,2,Q,e],**cheap({**c,Q:e},(*F,*G)))),flush=True)
