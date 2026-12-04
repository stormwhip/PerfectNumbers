"""Further cold h58 tertiary cuts, including two independently transferred lattice boxes."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Part58Low import RESIDUAL
from H58Tertiary import run,initial,P,Q
from H58Transfer import case

PLAN={2:{'lattice':(14,16),'carrier':(18,20)},8:{'tight':(6,8,10)}}
AFTER={2:[2,4,6,8,10,12],4:[2,4],8:[2,4]}


def verify():
    assert __debug__
    scopes={}
    for b,es in RESIDUAL.items():
        _,_,p,spec=initial(b);assert set(es)<=set(spec)
        done=[]
        for mode,cs in PLAN.get(b,{}).items():
            for c in cs:
                z=case(b,c) if mode=='lattice' else run(b,c,mode)
                assert z['closed'] and z['scope']==[12,58,P,2,Q[2],b,p,c]
                if mode=='lattice':assert z['remaining']==[] and z['checked']['polynomials']==832
                else:
                    assert z['free']==z['interior']==z['named']==0
                    assert all(c['complete'] and not c['open'] for c in z['carriers'])
                print(json.dumps(z,sort_keys=True),flush=True);done.append(c)
        assert len(done)==len(set(done)) and set(done)<=set(es)
        rest=sorted(set(es)-set(done));assert rest==AFTER[b]
        scopes[b]=dict(tertiary_owner=p,tertiary_closed=sorted(done),tertiary_remaining=rest)
    return dict(scope=[12,58,P,2],closed=False,by_secondary=scopes,prior_required='Part58Low.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
