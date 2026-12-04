"""Cold f12/h66 three-height diagnostic; not a whole-cell claim."""
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'B'))
import Roles
from Domain import BASE,E,O,R,registry,seed
from Linear import part

P=BASE[1]
Q=19839830693
H=2381199103376877204150795161


def run():
    assert __debug__
    hist=HERE.parents[1]/'B'
    reg=registry((hist.parent/'F/H78V4Registry.json',))
    O.owner_registry=lambda:reg
    root=seed(66)
    assert reg(Q) and R.C.valuation(part(R.SECOND[12],67),Q)==1
    assert R.C.valuation(E.state(root)[2],Q)==1
    assert R.C.valuation(E.state(root)[2],P)==1
    assert {1,2,4}<=set(E.split(root,P))
    for v in (1,2,4):
        rows={**root,P:v}
        targets=(Roles.T,Roles.S,*((P,) if v!=1 else ()))
        z=Roles.screen(rows,targets,(*BASE,Q,405041871821,H),layer='first')
        assert z['closed']==(v==1)
        print(json.dumps(dict(scope=[12,66,P,v],**z)),flush=True)


if __name__=='__main__':run()
