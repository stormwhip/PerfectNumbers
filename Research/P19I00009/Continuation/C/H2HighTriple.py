"""Cold scoped upper primary cuts by triple receiver price (f18/h2)."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H2Axis as A

E=(48,52,58)


def run():
    assert __debug__
    out=[]
    for e in E:
        d=A.run(heights=(e,),triple=True);assert d['scope']==[18,2] and d['owner']==206803 and d['exact_heights_excluded']==[e]
        r=d['cuts'][0];assert r['scope']==[18,2,206803,e] and r['closed'] and r['triple']['closed'] and r['linear'] is None
        out.append(r)
    return dict(scope=[18,2],owner=206803,cuts=out,exact_heights_excluded=list(E))


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args();z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H2HighTripleReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
