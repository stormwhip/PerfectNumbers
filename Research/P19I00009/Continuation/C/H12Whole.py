"""Cold full original (f,h)=(18,12) cell by exact primary-height coverage."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H1012Small,H1012Extra,H12SquareWhole,H12FourWhole,H12SixWhole,H12Eight,H12High
from H20Whole import check


def run():
    assert __debug__
    h=12;p=H1012Small.P[h];k=[18,h]
    def by_h(root):return next(x for x in root['fibers'] if x['scope']==k)
    a=by_h(H1012Small.run((h,)));steps=[check('H1012SmallReceipt.json',a,by_h)]
    assert a['owner']==str(p) and a['axis']==list(range(2,27,2)) and a['tail']==54
    seen=set(a['exact_heights_excluded']);assert seen=={18,20,22,24,26}
    for names,part in (('H1012Extra',by_h(H1012Extra.run())),('H12High',H12High.run())):
        assert part['scope']==k and part['owner']==str(p)
        steps.append(check(f'{names}Receipt.json',part,by_h if names=='H1012Extra' else lambda r:r))
        es=set(part['exact_heights_excluded']);assert es==({14,16} if names=='H1012Extra' else {10,12}) and not seen&es
        seen.update(es)
    for e,m in ((2,H12SquareWhole),(4,H12FourWhole),(6,H12SixWhole),(8,H12Eight)):
        z=m.run();steps.append(check(f'{m.__name__}Receipt.json',z))
        assert z['scope']==k+[p,e] and z['closed'] and e not in seen
        seen.add(e)
    assert seen==set(a['axis'])
    return dict(scope=k,owner=str(p),axis=a['axis'],tail=a['tail'],exact_heights_excluded=sorted(seen),cold_stages=steps,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args()
    z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H12WholeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
