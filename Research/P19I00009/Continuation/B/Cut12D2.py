"""Cold h12 A²/D² via all four heights of its 102-digit compulsory owner."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H12Joint import A,D,Y,DF,B,setup,run,prod
from Close32W2 import emit


def verify():
    assert __debug__
    r={**setup(),A:2,D:2};assert B.O.owner_registry()(Y) and B.R.C.sigma(D,2)==prod(DF[2])
    ys=B.E.split(r,Y);assert B.R.C.valuation(B.E.state(r)[2],Y)==1 and ys==[1,2,4,5]
    s=[12,12,A,2,D,2]
    for y in ys:
        z=run(2,'TSAD' if y==1 else 'TSY',de=2,ye=y)
        if y==1:assert z['why']=='fixed_euler' and z['floor']==2437
        else:assert z['why']=='abundance'
        emit(z,[*s,Y,y])
    return dict(scope=s,closed=True,whole_closed=False,remaining=[2,4,6],secondary_owner=D,secondary_remaining=[4],
                tertiary_owner=Y,tertiary_spectrum=ys,tertiary_remaining=[],prior_required='Part12Upper.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
