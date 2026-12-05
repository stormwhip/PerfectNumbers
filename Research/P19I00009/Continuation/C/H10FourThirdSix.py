"""Cold h10 chi-four tertiary-six terminal role composition only."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H10FourTertiary as A
from H20Whole import check


def run():
    return compose(A.run(4))


def compose(a):
    assert __debug__
    s=check('H10FourTertiary4Receipt.json',a);k=a['scope']+[A.R[4],6]
    assert a['remaining']==[6,14];z=next(z for z in a['cuts'] if z['scope']==k);b=z['linear']
    assert b['closed_interior'] and {'other','exterior_named'}<=set(z['two_target']['strict_roles'])
    c=A.run(4,carrier=6);assert c['scope']==b['scope']==k and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler' and c['closed_exterior']
    return dict(scope=k,axis_stage=s,linear=b,carrier=c,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H10FourThirdSixReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
