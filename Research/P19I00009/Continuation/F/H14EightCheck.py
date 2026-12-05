"""Cold whole h14/P8 exact secondary and tertiary subpartition."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H14Eight import ready,price,P,Q
from H14FixedCheck import check as fixed
from H14EightFree import check as last


def check():
    assert __debug__
    _,r,b,h=ready();assert b['spectrum']==[1,2,4,5,6,8] and b['first_unaffordable']==17
    f=fixed(8);assert f['closed'];print(json.dumps(f),flush=True)
    z=last();assert z['closed'] and z['typed']['free']==0 and z['carriers'][0]['stats']['crt']==24984;print(json.dumps(z),flush=True)
    d={}
    for e in (4,5,6,8):
        a=price({**r,Q:e},h);assert a['closed'];d[e]=a.get('floor',a.get('why'));print(json.dumps(dict(scope=[12,14,P,8,Q,e],**a)),flush=True)
    assert d=={4:2961,5:'abundance',6:3325,8:'odd'}
    return dict(scope=[12,14,P,8],secondary=b,leaves=9,fixed_euler=f['cut'],carrier_crt=24984,bank=d,remaining=[],closed=True)

if __name__=='__main__':
    assert sys.argv[1:]==['--check'];print(json.dumps(check()),flush=True)
