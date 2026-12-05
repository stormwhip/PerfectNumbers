"""Strict cold h58 tertiary cuts below the three remaining secondary heights."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H58Tertiary import initial,run,P,Q

PLAN={2:{'primary':(1,5,9,13,17,21,22,24,25,26,28,29,30)},
      4:{'pair':(1,5,9,13,17),'carrier':(6,8,10,12,14,16)},
      8:{'primary':(1,5,9,13,14,16,17,18,20,21,22,24,25,26),'carrier':(12,)}}
RESIDUAL={2:[2,4,6,8,10,12,14,16,18,20],4:[2,4],8:[2,4,6,8,10]}


def verify():
    assert __debug__
    result={}
    for b,modes in PLAN.items():
        _,_,p,es=initial(b);done=[]
        for m,cs in modes.items():
            for c in cs:
                z=run(b,c,m);assert z['closed'] and z['scope']==[12,58,P,2,Q[2],b,p,c]
                if 'carriers' in z:
                    assert z['free']==z['interior']==z['named']==0
                    assert all(x['complete'] and not x['open'] for x in z['carriers'])
                done.append(c);print(json.dumps(z,sort_keys=True),flush=True)
        assert len(done)==len(set(done)) and set(done)<=set(es)
        left=sorted(set(es)-set(done));assert left==RESIDUAL[b]
        result[b]=dict(tertiary_owner=p,tertiary_spec=es,tertiary_closed=sorted(done),tertiary_remaining=left)
    return dict(scope=[12,58,P,2],closed=False,by_secondary=result,prior_required='Cut58Q6.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
