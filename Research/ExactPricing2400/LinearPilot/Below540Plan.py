"""No-join exact scope and cost projections at and below Q540."""
import json,sys
from hashlib import sha256
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from PowerCutoff540 import F,H,R,BASE_R,BOTH_R,windows,refined,need,POWER
from PowerResidueJoin import join_power
from Cofactor import v,join
from ReusePlan import pieces

SCOPES=((1,540,144),(5,539,144),(3,539,144),(2,539,144),(1,539,144),
        (1,539,145),(1,539,146),(5,538,145),(3,538,145),(2,538,145),
        (1,538,145),(1,538,146),(1,538,148))
PIN='2e6430d7acb1404c9d5e05400c20262ea4a514eb9bca1a59b5d07a504c73b649'
CAP=100_000_000


def inspect(f,e,b):
    Q=f*10**e;K=10**b;rhs=K*BOTH_R//R
    F.R=BASE_R;windows.cache_clear()
    C=sorted(key for key in windows(K,Q) if key[0]==103)
    F.R=R;windows.cache_clear()
    required=[]
    def no_scan(z,l,lo,hi):
        if lo<=hi:required.append((l,lo,hi));raise ValueError('positive roughness scan required')
        return 0
    raw=(H/'Budget144Q540Power.json').read_bytes().replace(b'\r\n',b'\n')
    need(sha256(raw).hexdigest()==PIN,'Q540 reference changed')
    prior={tuple(x['key']):x for x in json.loads(raw)['tests']}
    unref=windows(rhs,Q)
    fallbacks=sorted((key,U) for key,U in unref.items() if key[0]==269 and key[2]==1 and key[1]%2 and U>=R**3)
    try:A,tr=refined(rhs,Q,scan=no_scan,ell_only=269)
    except ValueError:
        if not required:raise
        return dict(f=f,e=e,k=b,C=C,raw_fallbacks=fallbacks,rough_scan=required)
    def cost(key,lo,hi,reverse=False):
        l,c,a=key
        if key in POWER and not reverse:
            try:return join_power(F.A,l,a,c,lo,hi,POWER[key],cap=-1).get('projected_pairs',0)
            except ValueError as ex:
                if str(ex)!='prime-power filter not used in primary groups':raise
        return join(F.A,l,c if reverse else a,a if reverse else c,lo,hi,F.P,list_cap=16_000_000,cost_cap=-1).get('projected_pairs',0)
    rows=[]
    for key,U in sorted(A.items()):
        _,c,a=key
        old=prior.get(key)
        gaps=pieces(R,U,old['lower'],old['upper']) if old and old['power']==a and old['result']['excluded'] else [(R,U)]
        lo=v.ceil_iroot((F.A+U**a-1)//U**a,c);hi=F.root(F.A//R**a,c)
        full=min(cost(key,R,U),cost(key,lo,hi,True))
        new=[cost(key,i,j) for i,j in gaps]
        rows.append(dict(key=key,U=U,full=full,gaps=gaps,gap_costs=new))
    return dict(f=f,e=e,k=b,A=len(A),C=C,raw_fallbacks=fallbacks,refinements=len(tr),cap=CAP,
                max_full=max((r['full'] for r in rows),default=0),
                max_gap=max((v for r in rows for v in r['gap_costs']),default=0),
                total_new=sum(sum(r['gap_costs']) for r in rows),rows=rows)


if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--summary',action='store_true',help='omit per-key integer endpoints')
    a=ap.parse_args()
    for args in SCOPES:
        report=inspect(*args)
        if a.summary:report.pop('rows',None)
        print(json.dumps(report),flush=True)
