"""Cold full original (f,h)=(18,10) cell by exact primary-height coverage."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H1012Small,H1012Extra,H10EulerWhole,H10SquareWhole,H10FourWhole,H10Six
from H20Whole import check


def run(*,receipts_only=False):
    assert __debug__
    h=10;p=H1012Small.P[h];k=[18,h]
    def by_h(root):return next(x for x in root['fibers'] if x['scope']==k)
    def get(label,replay):
        return json.loads((HERE/f'{label}Receipt.json').read_bytes()) if receipts_only else replay()
    a=by_h(get('H1012Small',lambda:H1012Small.run((h,))));st=[check('H1012SmallReceipt.json',a,by_h)]
    assert a['scope']==k and a['owner']==str(p) and (a['axis'],a['tail'])==([1,2,4,5,6,8,9,10,12,13],27)
    b=by_h(get('H1012Extra',H1012Extra.run));st.append(check('H1012ExtraReceipt.json',b,by_h));assert b['scope']==k and b['owner']==str(p)
    seen=set(a['exact_heights_excluded']);assert seen=={5,9,10,12,13} and b['exact_heights_excluded']==[8]
    seen.add(8)
    for e,m in ((1,H10EulerWhole),(2,H10SquareWhole),(4,H10FourWhole),(6,H10Six)):
        z=get(m.__name__,m.run);st.append(check(f'{m.__name__}Receipt.json',z));assert z['scope']==k+[p,e] and z['closed'] and e not in seen
        seen.add(e)
    assert seen==set(a['axis'])
    return dict(scope=k,owner=str(p),axis=a['axis'],tail=a['tail'],exact_heights_excluded=sorted(seen),cold_stages=st,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true')
    ap.add_argument('--bind-receipts',action='store_true',help='assemble already cold-verified receipts without replaying arithmetic');a=ap.parse_args()
    assert not (a.check and a.bind_receipts)
    z=json.loads(json.dumps(run(receipts_only=a.bind_receipts)))
    if a.check:assert z==json.loads((HERE/'H10WholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
