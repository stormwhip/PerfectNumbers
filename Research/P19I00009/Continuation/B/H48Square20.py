"""Whole h48 secondary height 20: exact paid cyclotomic support and carrier proof."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H48Nested as A
from Scope import registry

FAC=(3,7,29,36541,52067,306377,2099756863,13629844369891,105272076870661,1066336996962344279971)


def run():
    assert __debug__
    old=A.initial; previous=A.K.get((2,20));base=A.O.owner_registry;g=registry((HERE/'H48HighSupportPrimes.json',))
    def init(e):
        z=old(e);r=A.O.owner_registry();A.O.owner_registry=lambda:lambda n:r(n) or g(n)
        q=z[1];assert q==40043070799 and A.R.C.sigma(q,20)%prod(FAC)==0
        assert all(A.O.owner_registry()(p) for p in FAC);return z
    A.initial=init; A.K[2,20]=(*(previous or ()),*FAC)
    try:z=A.run(2,20,'primary')
    finally:
        A.initial,A.O.owner_registry=old,base
        if previous is None:del A.K[2,20]
        else:A.K[2,20]=previous
    assert z['scope']==[12,48,A.P,2,40043070799,20] and z['closed'] and z['floor']==2595
    assert not any(z[k] for k in ('named','interior','free')) and [t.get('crt') for ok,n,t in z['carriers'] if ok and not n]==[390]
    return z


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(run(),sort_keys=True),flush=True)
