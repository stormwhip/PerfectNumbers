"""Complete h58 Q2 tertiary height 4 via exact fourth and fifth owner spectra."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H58Fourth import initial,verify as fourth,P,Q,A
from H58Fifth import fifth,FACT


def verify():
    assert __debug__
    _,_,w,fs=initial(2);assert w==5139030800958085467391 and fs==[2,4,6,8,10,12,14,16]
    sc=[12,58,P,2,Q[2],2,A.C[2],4]
    for e in fs[1:]:
        z=fourth(2,e,'carrier');assert z['closed'] and z['scope']==[*sc,w,e]
        print(json.dumps(z,sort_keys=True),flush=True)
    f=FACT[-1];ls=[2,4,6,8]
    for e in ls:
        z=fifth(e);assert z['closed'] and z['scope']==[*sc,w,2,f,e]
        if e==2:
            assert z['free']==z['named']==z['interior']==0 and z['pairs']==[52717,13366,0]
            assert all(x['complete'] and not x['open'] for x in z['carriers'])
            assert [x['stats'].get('crt',0) for x in z['carriers']]==[1224,828,0]
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=sc,closed=True,secondary_closed=False,tertiary_remaining=[2],fourth_owner=w,fourth_exhausted=fs,
                fifth_owner=f,fifth_exhausted=ls,prior_required='Cut58R12.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
