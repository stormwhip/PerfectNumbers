"""Split the forced q=305175781 at v5=12: q², q⁴ banned, or q^u with u>=6."""
import argparse,json
from R6ThreeCaps import check,E,P
Q=305175781

def run(which,L=701,K=65536):
    assert __debug__ and Q==P.R.C.sigma(5,12) and E.prime(Q)
    s=P.R.C.sigma(Q,2);extra=(271,9283,12340172617);assert s==3*271*9283*12340172617 and E.prime(3) and all(E.prime(q) for q in extra)
    assert P.R.C.sigma(Q,4)%11==0 and 11 in E.scope_data()['conditional_bans']
    rows=[]
    for label,u,e,qs in [('tail',6,None,()),('square',2,2,extra)]:
        if which not in ('both',label):continue
        z=check([12],L,K,[0,1000,2000,4000,8000],Q,u,e,qs);r,=z['results'];rows.append(dict(piece=label,result=r,stats=z['stats']))
    return dict(scope=[18,1,3,18,5,12],owner=Q,banned=4,rows=rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('which',choices=['tail','square','both']);p.add_argument('--L',type=int,default=701);p.add_argument('--K',type=int,default=65536);a=p.parse_args();print(json.dumps(run(a.which,a.L,a.K)),flush=True)
