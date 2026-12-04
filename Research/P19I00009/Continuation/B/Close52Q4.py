"""Cold h52 P2/Q4 exact tertiary and fourth closure."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H52Tertiary import OWNER,SPEC,Q4R2,run,P


def verify():
    assert __debug__
    w=OWNER[4];sc=[12,52,P,2,40043070799,4,w]
    for c in SPEC[4]:
        if c==2:continue
        z=run(4,c,'tight' if c==1 else 'own' if c in (4,6,8,10) else 'carrier')
        assert z['scope']==[*sc,c] and z['closed'];print(json.dumps(z,sort_keys=True),flush=True)
    v=Q4R2[-1];ds=[1,2,4,5,6,8,9,10,12,13,14]
    for d in ds:
        z=run(4,2,'fourth' if d in (2,4) else 'carrier',d=d);assert z['scope']==[*sc,2,v,d] and z['closed']
        if d in (2,4):
            assert z['free']==z['named']==z['interior']==0
            assert all(x['complete'] and not x['open'] for x in z['carriers'])
            assert [x['stats'].get('crt',0) for x in z['carriers']]==([6200,2974] if d==2 else [2976,0,0])
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=sc[:6],closed=True,whole_closed=False,tertiary_owner=w,tertiary_exhausted=SPEC[4],
                fourth_owner=v,fourth_exhausted=ds,secondary_remaining=[2,8],prior_required='Close52Q6.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
