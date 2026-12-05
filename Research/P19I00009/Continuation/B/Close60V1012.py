"""Cold replay complete primary heights 10 and 12 in f12 / h60."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Mid import P,verify as project
from MidNext import AFTER

PREVIOUS=tuple(a for a in AFTER if a not in (6,8))
AFTER_1012=(1,2,4)


def verify():
    assert __debug__ and PREVIOUS==(1,2,4,10,12)
    done=set()
    for a,ds,ps,cs,n in ((10,[13,61,11],[910309,209515,0],[1876,926,0],21),
                         (12,[13,61,13],[0,0,0],[0,0,0],19)):
        z=project(60,a,mode='carrier'); assert z['scope']==[12,60,P,a] and z['closed']
        assert z['pairs']==ps and z['coord_cuts']==n
        assert z['free']==z['named']==z['interior']==0
        assert [r['d'] for r in z['carriers']]==ds and all(r['complete'] and not r['open'] for r in z['carriers'])
        assert [r['stats'].get('crt',0) for r in z['carriers']]==cs
        done.add(a);print(json.dumps(z,sort_keys=True),flush=True)
    assert done<=set(PREVIOUS) and sorted(set(PREVIOUS)-done)==list(AFTER_1012)
    return dict(scope=[12,60],status='OPEN',whole_closed=False,primary_owner=P,
                closed_heights=sorted(done),remaining=list(AFTER_1012),prior_required='Close60V68.py --check')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
