"""Additional exact required heights on three original h6 triples."""
import json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import X4JointPrices as K
from Close22 import exact_split,close_leaf
from H26 import E


def check(a,x):
    _,_,h=K.setup();z=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B',str(HERE/'H6Parent.py'),str(a),str(x)]))
    r=dict(z['rows']);s=z['scope'];p,cut={(2,2):(9163816273,[61,62,64,65]),(2,28):(278666279,[44,46,48,50]),
        (22,2):(61,[50,52,56,58,60,62,66,68,70,72,76,78,80,82,86,88,90,92,96,98,100,102,106,108])}[a,x]
    ax=exact_split(r,p,E.split(r,p));assert set(cut)<=set(ax['spectrum'])
    leaves=[close_leaf({**r,p:e},s+[p,e],h) for e in cut];assert all(v['closed'] for v in leaves)
    return dict(scope=s,split=ax,excluded=cut,leaves=leaves)


if __name__=='__main__':print(json.dumps(check(*map(int,sys.argv[1:]))))
