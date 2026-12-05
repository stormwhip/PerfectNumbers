"""Cold h10 exact primary-four complete cover of obligatory 7464881."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H10FourChild as A,H10FourLow,H10FourCarrier,H10FourSix,H10FourTen,H10FourTertiary2Whole,H10FourTertiary4Whole
from H20Whole import check


def run(*,receipts_only=False):
    assert __debug__
    def get(label,replay):
        return json.loads((HERE/f'{label}Receipt.json').read_bytes()) if receipts_only else replay()
    k=[18,A.A.H,A.A.P,4];st=[];done=set();seen=None
    for label,replay in (('H10FourChild',A.run),('H10FourOther',lambda:A.run(A.MORE)),('H10FourLow',H10FourLow.run),
                         ('H10FourCarrier',H10FourCarrier.run),('H10FourEight',lambda:H10FourCarrier.run((8,)))):
        z=get(label,replay)
        st.append(check(f'{label}Receipt.json',z)); assert z['scope']==k
        if seen is None:
            assert z['owner']==A.B and z['axis']==A.AXIS and z['tail']==96
            seen=set(z['axis'])
        es=set(z['exact_heights_excluded']);assert es<=seen and not done&es;done.update(es)
    assert seen-done=={2,4,6,10}
    for e,m in ((2,H10FourTertiary2Whole),(4,H10FourTertiary4Whole),(6,H10FourSix),(10,H10FourTen)):
        z=get(m.__name__,m.run);st.append(check(f'{m.__name__}Receipt.json',z));assert z['scope']==k+[A.B,e] and z['closed']
        done.add(e)
    assert done==seen
    return dict(scope=k,owner=A.B,axis=sorted(seen),tail=96,remaining=[],cold_stages=st,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true')
    ap.add_argument('--bind-receipts',action='store_true',help='assemble already cold-verified receipts without replaying arithmetic');a=ap.parse_args()
    assert not (a.check and a.bind_receipts)
    z=json.loads(json.dumps(run(receipts_only=a.bind_receipts)))
    if a.check:assert z==json.loads((HERE/'H10FourWholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
