"""Try the last low v97=6 leaf using authenticated final square factors."""
import json,sys
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from Anchor97End import TASKS,FACTORS,assess,H,R,E,O,ROOT,SCOPE,exact_split

def work():
    _,_,fixed=H.K.setup(); reg=O.owner_registry()
    zz=json.loads(H.K.subprocess.check_output([sys.executable,'-I','-S','-B',str(H.HERE/'H6Parent.py'),'22','2']))
    p=1890771811;t=567661;fs=(3,2017,6829,152407,t)
    assert zz['scope']==SCOPE and R.C.sigma(p,2)==prod(fs) and all(reg(q) for q in fs)
    s=SCOPE+[61,2,97,6,20241187,2,p,2];r={**dict(zz['rows']),61:2,97:6,20241187:2,p:2}
    hints=(*fixed,*FACTORS[6],*TASKS[0][-1],*fs,37,61,97,3,13)
    z=assess(r,s,hints)
    if not z['closed']:
        ax=exact_split(r,t,E.split(r,t));ls=[assess({**r,t:i},s+[t,i],hints) for i in ax['spectrum']]
        z=dict(scope=s,closed=all(w['closed'] for w in ls),split=ax,leaves=ls,remaining=[w['scope'] for w in ls if not w['closed']])
    print(z['closed'],[w[-1] for w in z.get('remaining',[])],file=sys.stderr,flush=True)
    return z

if __name__=='__main__':assert __debug__;print(json.dumps(work(),sort_keys=True))
