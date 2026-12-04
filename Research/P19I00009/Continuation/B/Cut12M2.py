"""Cold h12 A4/J2/N2/M2: exact O split exhausts six even heights."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H12Joint import A,J,N,M,O2,B,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    s=[12,12,A,4,J,2,N,2,M,2];r={**setup(),A:4,J:2,N:2,M:2};os=B.E.split(r,O2)
    assert os==[2,4,6,8,10,12] and B.R.C.valuation(B.E.state(r)[2],O2)==1
    for a in os:
        z=run(4,'TSAO' if a==2 else 'TSO',je=2,ne=2,me=2,oe=a)
        if a==2:
            assert z['floor']==2539 and z['pairs']==[32088,1967] and z['qcuts']==3
            assert [c['stats'].get('crt',0) for c in z['carriers']]==[9806,2054]
        emit(z,[*s,O2,a])
    return dict(scope=s,closed=True,whole_closed=False,owner=O2,spectrum=os,remaining=[],prior_required='Cut12J4.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
