"""Partition v5=6 at q=19531; no closure unless all certified pieces succeed."""
import argparse,json
from R6ThreeCaps import check,E,P
Q=19531
ROWS={2:(127159831,),4:(191,4760281,32009891),8:(739,72073,127159831,347383020697513453),14:(191,1021,127159831,4760281,18212011,32009891,65424503101,17404018029691),18:(68059,495278418470579,882216833181701),22:(59256204507977681,),26:(487,739,72073,127159831,347383020697513453),28:(6438764963,)}

def run(hs,L=701,K=65536):
    assert __debug__ and Q==P.R.C.sigma(5,6) and E.prime(Q);rows=[]
    # 24 means the entire even tail, not exact 24; other omitted positive
    # even values 6,10,12,16,20 are excluded by R6OwnerReceipt.
    for u in hs:
        assert u in (-24,24,36) or u in ROWS;qs=(191,251,16301,4760281,32009891) if u==-24 else ROWS.get(u,());t=None if u in (24,36) else abs(u);u=abs(u)
        z=check([6],L,K,[0,2000,4000,8000],Q,u,t,qs);r,=z['results'];rows.append(dict(height=u,tail=t is None,result=r,stats=z['stats']))
    return dict(scope=[18,1,3,18,5,6],owner=Q,rows=rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('hs',type=int,nargs='+');p.add_argument('--L',type=int,default=701);p.add_argument('--K',type=int,default=65536);a=p.parse_args();print(json.dumps(run(a.hs,a.L,a.K)),flush=True)
