"""Close Q6 with TSQ recipients after the G complement with G2/H6 already covered."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import H32Joint as B
from Roles import T,S
from Close32W2 import emit


def verify():
    assert __debug__
    q,g=6,6
    saved,price=B.C.output,B.paid_cost;targets=(T,S,B.Q)
    def project(rows,original,names):
        memo=B.C.V.cost
        def use(a,b,c=(),*,details=False):
            assert b==targets
            return memo(a,original,c,details=details)
        B.C.V.cost=use
        try:return saved(rows,targets,names)
        finally:B.C.V.cost=memo
    B.C.output=project
    B.paid_cost=lambda r,t,n,*,details:price(r,targets,n,details=details)
    try:z=B.run(q,g=g,mode='latest',paid=True)
    finally:B.C.output,B.paid_cost=saved,price
    z['targets']=targets;s=[12,32,B.Q,q,B.G,g]
    assert z['floor']==2569 and z['pairs']==[203882,534,12243,1610] and z['qcuts']==3
    assert [a['stats'].get('crt',0) for a in z['carriers']]==[15180,48,3594,270]
    emit(z,s)
    return dict(scope=s[:4],closed=True,last_alternate=[B.G,g],whole_closed=False,owner=B.Q,remaining=[4],
                alternate_owner=B.G,alternate_remaining={4:[2,6]},prior_required='Cut32Q4G8.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
