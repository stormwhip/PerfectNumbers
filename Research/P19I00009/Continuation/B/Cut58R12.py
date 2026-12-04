"""One degree-13 h58 tertiary exclusion using verified factors and actual live receiver R."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H58Tertiary import A,run,P,Q,O,R,cost,accepts


def verify():
    assert __debug__
    p=A.C[2];e=12;f=(2731,3988443188003)
    reg=O.owner_registry();assert all(reg(q) and R.C.sigma(p,e)%q==0 for q in f)
    C=A.Carrier;output,old,ft=C.output,C.V.cost,C.V.fermat
    facts=A.FACT[p];assert e not in facts
    facts[e]=f;C.output=lambda r,t,n:output(r,(*t,p),n);C.V.cost,C.V.fermat=cost,accepts
    try:z=run(2,e,'carrier')
    finally:
        facts.pop(e);C.output,C.V.cost,C.V.fermat=output,old,ft
    assert z['scope']==[12,58,P,2,Q[2],2,p,e] and z['closed']
    assert z['interior']==z['free']==z['named']==0 and z['pairs']==[0,0,0] and z['qcuts']==39
    assert all(x['complete'] and not x['open'] for x in z['carriers'])
    print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=z['scope'],closed=True,secondary_closed=False,tertiary_remaining=[2,4],prior_required='Cut58R68.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
