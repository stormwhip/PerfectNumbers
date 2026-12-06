"""Try exact additional splits on the four surviving anchor terminal scopes."""
import json,sys
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from AnchorDelta import assess,H,R,E,O,ROOT,SCOPE,exact_split,RAW

TASKS={2:(97,(3,13,97)),6:(138161295607249,(3,6619231,138161295607249,52379047267)),8:(1001839,(3,13,19,97,139,31231,62617,903870199,1001839))}

def work(selected):
    _,_,fixed=H.K.setup(); reg=O.owner_registry()
    zz=H.K.json.loads(H.K.subprocess.check_output([sys.executable,'-I','-S','-B',str(H.HERE/'H6Parent.py'),'22','2']))
    assert zz['scope']==SCOPE
    rt=dict(zz['rows']);out=[]
    for h in selected:
        sr=SCOPE+[ROOT,h];rr={**rt,ROOT:h};p,fs=TASKS[h]
        if h in (6,8):
            sq=52379047267 if h==6 else 903870199
            rr[sq]=2;sr+=[sq,2]
            assert R.C.sigma(ROOT,h)%sq==0
        else:sq=ROOT
        assert (R.C.sigma(ROOT,h)*R.C.sigma(sq,rr[sq]) if sq!=ROOT else R.C.sigma(ROOT,h))%prod(fs)==0
        assert all(reg(q) for q in fs) and p in fs
        hints=(*fixed,*fs,37,61,13,3); axis=exact_split(rr,p,E.split(rr,p));leaves=[]
        for e in axis['spectrum']:
            rows={**rr,p:e};s=sr+[p,e];z=assess(rows,s,hints);leaves.append(z)
            print(h,e,z['closed'],z.get('why',''),file=sys.stderr,flush=True)
        out.append(dict(scope=sr,closed=all(z['closed'] for z in leaves),split=axis,leaves=leaves,remaining=[z['scope'] for z in leaves if not z['closed']]))
    return dict(scope=SCOPE,results=out)

if __name__=='__main__':
    assert __debug__; print(json.dumps(work(list(map(int,sys.argv[1:])) or sorted(TASKS)),sort_keys=True))
