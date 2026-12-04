"""h58 P2/Q2/R10: verified ECPP full sigma, its sole compatible height, strict return price."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H58Tertiary import initial,P,Q,E,O,R
from Scope import registry
from Roles import T,S,screen
from Part58LowNext import AFTER

FOURTH=301634411791495202648438156048636327429127357945851619069985634575338185635831514892225209467472889424900319818974765166111223


def verify():
    assert __debug__ and 10 in AFTER[2]
    z,hs,r,es=initial(2);assert 10 in es and r==3531409562053
    z[r]=10;file=HERE/'H58R10Prime.json';proof=json.loads(file.read_bytes())
    assert proof['schema']=='V22ECPP1' and set(proof['ecpp'])=={str(FOURTH)}
    assert registry((file,))(FOURTH) and R.C.sigma(r,10)==FOURTH
    old=O.owner_registry;reg=old();O.owner_registry=lambda:lambda p:p==FOURTH or reg(p)
    try:
        assert R.C.valuation(E.state(z)[2],FOURTH)==1
        es=E.split(z,FOURTH);assert es==[2]
        z[FOURTH]=2;info=screen(z,(T,S,P),hs,layer='first')
    finally:O.owner_registry=old
    assert info['closed'] and info['interior']==info['exterior']==0 and info['nonlin_floor']==2745
    print(json.dumps(dict(scope=[12,58,P,2,Q[2],2,r,10,FOURTH,2],**info),sort_keys=True),flush=True)
    return dict(scope=[12,58,P,2,Q[2],2,r,10],closed=True,secondary_closed=False,fourth_owner=FOURTH,fourth_exhausted=es,
                tertiary_remaining=sorted(set(AFTER[2])-{10}),prior_required='Part58LowNext.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
