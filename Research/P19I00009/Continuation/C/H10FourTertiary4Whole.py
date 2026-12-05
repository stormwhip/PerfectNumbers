"""Cold h10 exact chi-four tertiary whole union of 398330107402561091 heights."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H10FourTertiary as A,H10FourThirdSix,H10FourThird14
from H20Whole import check


def run():
    assert __debug__
    a=A.run(4);k=a['scope'];assert a['owner']==A.R[4] and a['remaining']==[6,14]
    s=[check('H10FourTertiary4Receipt.json',a)]
    for e,m in ((6,H10FourThirdSix),(14,H10FourThird14)):
        z=m.compose(a) if e==6 else m.run()
        s.append(check(f'{m.__name__}Receipt.json',z));assert z['scope']==k+[A.R[4],e] and z['closed']
    return dict(scope=k,owner=A.R[4],remaining=[],cold_stages=s,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H10FourTertiary4WholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
