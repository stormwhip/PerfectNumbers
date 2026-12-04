"""Whole (12,38) exclusion: close the last frozen row 45627."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scope import E,R,H38_PARENT,H38_EXPORT,h38_frozen
from H38Joint import state,evidence,OWNERS
from Part38 import PLAN as EARLY
from Part38More import PLAN as MORE

Q=214235969289761221171
PRIOR=['Part38.py --check','Part38More.py --check','Part38R45642.py --check']


def verify():
    assert __debug__
    cover=[45366,*EARLY,*MORE,45640,45642,45627]
    assert sorted(cover)==[x['row'] for x,_,_ in h38_frozen()] and len(cover)==22
    x,r,n,_=state(45627,True)
    assert Q in n and R.C.valuation(E.state(r)[2],Q)==1 and Q%4==3
    h=E.split(r,Q);assert h==[2,4,6,8,10,12,14,16]
    for k in h:
        z=evidence(45627,(OWNERS[-1],Q),run=True,extra=True,child=(Q,k),paid=k==2)
        assert z['closed'] and z['scope']==[12,38] and z['row']==45627 and z['child']==[Q,k]
        if k in (4,8,12,14):assert z['why']=='abundance'
        else:
            assert z['free']==z['interior']==z['named']==0
            assert all(a['complete'] and not a['open'] for a in z['carriers'])
            if k==2:
                assert z['pairs']==[0,147196,0] and z['qcuts']==5
                assert [a['stats'].get('crt',0) for a in z['carriers']]==[0,27170,0]
            else:assert z['pairs']==[0]*4
        print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,38],closed=True,whole_closed=True,parent_sha256=H38_PARENT,export_sha256=H38_EXPORT,
                stock_after=[27895,22],frozen_rows_exhausted=sorted(cover),remaining=[],last_row=45627,
                last_seed_sha256=sha256(x['seed'].encode('ascii')).hexdigest(),last_owner=Q,last_owner_heights=h,prior_required=PRIOR)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
