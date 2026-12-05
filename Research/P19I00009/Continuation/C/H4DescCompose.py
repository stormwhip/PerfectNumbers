"""Cold compositor for five scoped descendant axes; no original h4 closure."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H4Desc as D,H4DescTerminal as T,H4DescInterior as I


def normalize(z):return json.loads(json.dumps(z))

def run():
    assert __debug__
    branches=[]
    for v in D.Q:
        a=normalize(D.run(v));assert a==json.loads((HERE/f'H4Desc{v}Receipt.json').read_bytes())
        f={4:(22,I.run),6:(8,lambda:T.run(6,8)),10:(6,lambda:T.run(10,6))}.get(v)
        if f:
            e,g=f;r=normalize(g());name='H4Desc4Interior22Receipt.json' if v==4 else f'H4Desc{v}Terminal{e}Receipt.json'
            assert r==json.loads((HERE/name).read_bytes()) and r['closed'] and r['scope']==a['scope']+[a['owner'],e] and e in a['remaining']
            c=[e]
        else:c=[]
        done=sorted(set(c)|set(a['exact_heights_excluded']));other=sorted(set(a['axis'])-set(done))
        assert other and set(a['axis'])==set(other)|set(done) and not set(done)&set(other)
        branches.append(dict(scope=a['scope'],owner=a['owner'],axis=a['axis'],tail=a['tail'],exact_heights_excluded=done,remaining=other,closed=False))
    return dict(scope=[18,4],primary=D.A.P,nested=branches,closed=False)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args();z=normalize(run())
    if a.check:assert z==json.loads((HERE/'H4DescComposeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
