"""Exact h52 secondary complements on the two surviving primary heights."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H52Alt import run as alt
from H52Narrow import setup,run,P

PLAN={2:{b:'carrier' if b>=32 else 'tight' for b in range(20,41,2)},
      10:{b:'carrier' for b in range(6,31,2)}}


def verify():
    assert __debug__
    facts={}
    for a,cuts in PLAN.items():
        _,_,q,es=setup(a,2);done=list(cuts)
        for b,t in cuts.items():
            z=run(a,b,t);assert z['closed'] and z['scope']==[12,52,P,a,q,b]
            print(json.dumps(z,sort_keys=True),flush=True)
        if a==10:
            z=alt(4,None,'tight');assert z['closed'] and z['scope']==[12,52,P,10,q,4]
            assert z['free']==z['named']==z['interior']==0 and z['pairs']==[640112,0,0] and z['qcuts']==79
            assert [x['stats'].get('crt',0) for x in z['carriers']]==[372,0,0]
            assert all(x['complete'] and not x['open'] for x in z['carriers'])
            print(json.dumps(z,sort_keys=True),flush=True);done.append(4)
        left=sorted(set(es)-set(done));assert left==({2:list(range(2,19,2)),10:[2]}[a])
        facts[a]=dict(owner=q,spectrum=es,covered=sorted(done),remaining=left)
    return dict(scope=[12,52],whole_closed=False,primary_remaining=[2,10],by_primary=facts,prior_required='Close52V4.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
