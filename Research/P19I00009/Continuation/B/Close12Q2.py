"""Cold final h12 A² D⁴ P¹⁰ after the accepted primary complement."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H12Joint as M
from Part32Q4G6 import PI
from Close32W2 import emit


def verify():
    assert __debug__
    B=M.B;saved,f0,old=M.setup,B.F,B.O.owner_registry
    f=(23,5171,4872809107,PI);g=M.registry((HERE/'H32P10Prime.json',))
    def auth():
        r=saved();rg=B.O.owner_registry();B.O.owner_registry=lambda:lambda p:g(p) or rg(p)
        assert prod(f)==B.R.C.sigma(B.P,10) and all(B.O.owner_registry()(p) for p in f)
        return r
    M.setup,B.F=auth,{**f0,10:f}
    try:z=M.run(2,'TSD',p=10,de=4)
    finally:M.setup,B.F,B.O.owner_registry=saved,f0,old
    assert z['floor']==2684 and z['pairs']==[0,0] and z['qcuts']==0
    emit(z,[12,12,M.A,2,B.P,10,M.D,4])
    return dict(scope=[12,12,M.A,2],closed=True,whole_closed=False,remaining=[4,6],last_scope=z['scope'],
                primary_remaining=[],secondary_remaining=[],prior_required='Part12D4.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
