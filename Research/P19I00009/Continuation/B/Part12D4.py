"""Cold cover 22 of the 23 compulsory primary heights under h12 A² D⁴."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H12Joint import A,D,B,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    r={**setup(),A:2,D:4};p=B.P
    assert B.O.owner_registry()(p) and B.R.C.valuation(B.E.state(r)[2],p)==1
    ps=B.E.split(r,p);assert ps==[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30]
    for a in sorted(set(ps)-{10}):
        z=run(2,'TSD',p=a,de=4)
        if a==4:assert z['pairs']==[15790,6460] and [x['stats'].get('crt',0) for x in z['carriers']]==[3837,2480]
        emit(z,[12,12,A,2,p,a,D,4])
    return dict(scope=[12,12,A,2,D,4],whole_closed=False,remaining=[2,4,6],secondary_remaining=[4],
                primary_owner=p,primary_spectrum=ps,primary_remaining=[10],prior_required='Cut12D2.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
