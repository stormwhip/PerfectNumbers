"""Cold upper-primary three-receiver scoped cuts for original f18/h4."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H4Triple as A

E=(40,)


def run():
    assert __debug__
    out=[]
    for e in E:
        d=A.run((e,));assert d['scope']==[18,4] and d['owner']==13299301 and d['exact_heights_excluded']==[e]
        r=d['cuts'][0];assert r['scope']==[18,4,13299301,e] and r['closed'] and r['triple']['closed'] and r['linear'] is None
        out.append(r)
    return dict(scope=[18,4],owner=13299301,cuts=out,exact_heights_excluded=list(E))


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args();z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H4HighTripleReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
