"""Cheap exact high branches in the f12 h26 owner spectrum."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H26 import check,P,Q,F,E,R,seed
from H54Tight import evaluate


def run(es):
    a=check();z=a['primary'];r=seed(26);hints=(*a['named'],*F[3],*F[9],Q)
    out={}
    for e in es:
        assert e in z['spectrum']
        try:k=evaluate(r,e,P,hints)
        except AssertionError:k=dict(closed=False,reason='guard')
        out[e]=k
        print(json.dumps(dict(scope=[12,26,P,e],**k)),flush=True)
    return dict(scope=[12,26],split=z,closed_heights=[h for h,k in out.items() if k['closed']],remaining=[h for h in z['spectrum'] if h not in out or not out[h]['closed']],closed=False)

if __name__=='__main__':print(json.dumps(run(tuple(map(int,sys.argv[1:])))),flush=True)
