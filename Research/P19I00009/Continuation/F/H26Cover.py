"""Independent scoped h26 primary partial cover, with exact complement."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H26Abundance import run,setup
from H26High import evaluate,seed,P
from H26Ten import run as ten

MIDDLE=[22,26,28,30,36,40,42,46,48]
AB=[1,4,5,9,12,13,14,17,21,24,25,29,32,33,34,37,38,41,44,45,49]


def check():
    assert __debug__
    a=run();sp=a['split'];assert a['abundance_closed']==AB
    assert set(MIDDLE)<=set(a['remaining']);r=seed(26);_,h=setup();banks={}
    for e in MIDDLE:
        z=evaluate(r,e,P,h);assert z['closed'];print(json.dumps(dict(scope=[12,26,P,e],**z)),flush=True)
        banks[e]=z['floor']
    b=ten();assert b['closed'] and b['scope']==[12,26,P,10]
    left=sorted(set(sp['spectrum'])-set(AB)-set(MIDDLE)-{10})
    assert left==[2,6,8,16,18,20]
    return dict(scope=[12,26],split=sp,abundance_closed=AB,bank=banks,nested_closed=[10],remaining=left,closed=False)

if __name__=='__main__':
    assert sys.argv[1:]==['--check']
    print(json.dumps(check()),flush=True)
