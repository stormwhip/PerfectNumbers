"""Cold h12 A⁴: exclude the top five exact J heights."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H12Joint import A,J,B,setup,run
from Close32W2 import emit


def verify():
    assert __debug__
    r={**setup(),A:4};s=[12,12,A,4]
    js=B.E.split(r,J);assert js==list(range(2,21,2)) and B.R.C.valuation(B.E.state(r)[2],J)==1
    for j in js[5:]:
        z=run(4,'TSJ',je=j)
        if j==12:assert z['floor']==2618 and z['pairs']==[16602,0,0] and z['carriers'][0]['stats']['crt']==20
        emit(z,[*s,J,j])
    return dict(scope=s,whole_closed=False,remaining=[4,6],quartic_owner=J,quartic_spectrum=js,quartic_remaining=js[:5],
                prior_required='Close12Q2.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
