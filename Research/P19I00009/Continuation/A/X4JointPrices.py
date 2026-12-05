"""Apply the f12 exact role-price kernel to the x4 *joint* residual, not either marginal."""
import json,sys,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'F'))
from Close22 import close_leaf
from H26 import registry,O,R
B=23280019128724694477380389391
P,Q=331711,418699


def setup():
    p=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B',str(HERE/'H6Parent.py'),'2','4']))
    r=dict(p['rows']);s=p['scope']+[B,6,25439,2];r.update({B:6,25439:2})
    assert r[719850697]==4 and R.C.sigma(719850697,4)%B==0 and R.C.sigma(B,6)%25439==0
    from FactorAxes import verify_prime
    reg=registry(()); book={str(B):[(12315951853,1,2),(63007768046375821,1,2)]}
    assert verify_prime(B,book,reg)
    O.owner_registry=lambda:lambda q:q==B or reg(q)
    h=(181,499,15901,38167,38239,Q,11,911,1151,B,P,25439,3,7,19,37,43)
    return r,s,h


def check():
    r,s,h=setup();cuts=[(36,b) for b in [2,4,12,16,22,24,28,30,36,40,42]]+[(12,b) for b in [36,38,40,42]]
    leaves=[close_leaf({**r,P:a,Q:b},s+[P,a,Q,b],h) for a,b in cuts]
    assert all(x['closed'] for x in leaves)
    return dict(scope=s,owners=[P,Q],excluded=cuts,leaves=leaves)


if __name__=='__main__':print(json.dumps(check()))
