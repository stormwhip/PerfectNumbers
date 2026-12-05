"""Cold h2 exact primary/descendant subtotal; unresolved leaves are explicit."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H2Axis as A,H2Forced84 as F,H2Desc as D,H2DescInterior as I,H2Desc6Terminal as T


def verified(z,tag):
    z=json.loads(json.dumps(z));assert z==json.loads((HERE/(tag+'Receipt.json')).read_bytes());return z


def run():
    assert __debug__
    a=verified(A.run(),'H2Axis');k=a['scope'];p=a['owner']
    f=verified(F.run(),'H2Forced84');assert f['scope']==k+[p,84] and f['closed'] and 84 in a['remaining']
    done=sorted([*a['exact_heights_excluded'],84]);left=sorted(set(a['axis'])-set(done));nested=[]
    for v,extra in ((4,(28,30)),(6,(6,14,16)),(16,()),(18,())):
        b=verified(D.run(v),f'H2Desc{v}');q=b['owner'];base=b['scope'];assert base==k+[p,v] and v in left
        for e in extra:
            z=verified(T.run(),'H2Desc6Terminal6') if (v,e)==(6,6) else verified(I.run(v,e),f'H2Desc{v}Interior{e}')
            assert z['scope']==base+[q,e] and z['closed'] and e in b['remaining']
        ex=sorted(set(extra)|set(b['exact_heights_excluded']));rem=sorted(set(b['axis'])-set(ex));assert rem
        nested.append(dict(scope=base,owner=q,axis=b['axis'],tail=b['tail'],exact_heights_excluded=ex,remaining=rem,closed=False))
    assert left
    return dict(scope=k,owner=p,axis=a['axis'],tail=a['tail'],exact_heights_excluded=done,remaining=left,nested=nested,closed=False)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args();z=run()
    if a.check:assert z==json.loads((HERE/'H2DescComposeReceipt.json').read_bytes())
    print(json.dumps(z,indent=2))
