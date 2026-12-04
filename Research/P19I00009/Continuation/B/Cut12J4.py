"""Cold h12 A⁴ J⁴: all five compulsory W heights."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H12Joint import A,J,JF,B,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    w=JF[4][-1];s=[12,12,A,4,J,4];r={**setup(),A:4,J:4}
    ws=B.E.split(r,w);assert B.R.C.valuation(B.E.state(r)[2],w)==1 and ws==[1,2,4,5,6]
    for a in ws:
        z=run(4,'TSAJW' if a==2 else 'TSW',je=4,we=a)
        if a==2:
            assert z['floor']==2624 and z['pairs']==[127758,0,0] and z['qcuts']==13
            assert [x['stats'].get('crt',0) for x in z['carriers']]==[2166,0,0]
        emit(z,[*s,w,a])
    return dict(scope=s,closed=True,whole_closed=False,remaining=[4],quartic_remaining=[2],
                nested_owner=w,nested_spectrum=ws,nested_remaining=[],prior_required='Cut12J6.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
