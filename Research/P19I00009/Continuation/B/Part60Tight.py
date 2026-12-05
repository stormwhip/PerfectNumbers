"""Cold replay two further h60 P2 exponent cuts under the prepaid receiver bank."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Part60V2 import P, SECOND, REMAIN
from Tight60 import check

AFTER=(2,4,8)


def verify():
    assert __debug__
    done=[]
    for b,ds,cs,qc in ((6,[13,61],[22271,8614],22),(16,[13,61,17],[0,0,0],0)):
        assert b in REMAIN
        z=check(b,'both'); assert z['scope']==[12,60,P,2,SECOND,b] and z['closed'] and not z['incomplete']
        assert z['free']==z['named']==z['interior']==0 and z['coord_cuts']==qc
        assert [c['d'] for c in z['carriers']]==ds and all(c['complete'] and c['open']==0 for c in z['carriers'])
        assert [c['stats'].get('crt',0) for c in z['carriers']]==cs
        done.append(b);print(json.dumps(z,sort_keys=True),flush=True)
    assert list(AFTER)==sorted(set(REMAIN)-set(done))
    return dict(scope=[12,60,P,2],status='OPEN',whole_closed=False,secondary_owner=SECOND,
                closed_heights=done,remaining=list(AFTER),prior_required='Part60V2.py --check')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
