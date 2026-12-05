"""Additional exact upper primary scopes, disjoint from the frozen h2/h4 batches."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H2Axis as A,H4Triple as B

E={2:(46,),4:(36,)}


def run():
    assert __debug__
    out=[]
    for h,es in E.items():
        p={2:206803,4:13299301}[h]
        for e in es:
            d=A.run(heights=(e,),triple=True) if h==2 else B.run((e,))
            assert d['scope']==[18,h] and d['owner']==p and d['exact_heights_excluded']==[e]
            r=d['cuts'][0];assert r['scope']==[18,h,p,e] and r['closed'] and r['triple']['closed'] and r['linear'] is None
            out.append(r)
    return dict(scope=[18],cuts=out,exact_scopes_excluded=[x['scope'] for x in out])


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args();z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'UpperTripleExtensionReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
