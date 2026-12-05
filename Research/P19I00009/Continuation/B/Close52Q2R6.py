"""Cold complete h52 Q2/R6 on the compulsory fourth six-height cover."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H52Tertiary import OWNER,run,P
from H58Fourth import NEW


def verify():
    assert __debug__
    sc=[12,52,P,2,40043070799,2,OWNER[2],6];w=NEW[6][0][-1];ds=[1,2,4,5,6,8]
    for d in ds:
        z=run(2,6,'fourth' if d==2 else 'carrier',d=d);assert z['scope']==[*sc,w,d] and z['closed']
        if d==2:
            assert z['free']==z['named']==z['interior']==0 and z['pairs']==[145953,25357,0] and z['qcuts']==6
            assert all(x['complete'] and not x['open'] for x in z['carriers'])
            assert [x['stats'].get('crt',0) for x in z['carriers']]==[5616,2434,0]
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=sc,closed=True,whole_closed=False,fourth_owner=w,fourth_exhausted=ds,
                tertiary_remaining={2:[2,4],8:[2]},prior_required='Part52Tertiary.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
