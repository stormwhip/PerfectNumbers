"""Exact projected join sizes for corrected lower bands; never run a nonempty join."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from hashlib import sha256
import json
from SatelliteCutoff import F,H,R,BASE_R,BOTH_R,windows,refined,need,join,v
from ReusePlan import pieces

Q546_PIN='86e49d731d4f621dc6c16b2db38027e14bfface4a85b3a4f069241429543e5bb'

SCOPES=((132,546),(132,545),(132,544),(136,545),(136,544),(136,543),
        (140,545),(140,544),(140,543),(144,543),(144,542),(148,540))


def no_scan(Z,l,lower,upper):
    need(upper<lower,'new rough trial required')
    return 0


def plan(k,q):
    K,Q=10**k,10**q
    F.R=BASE_R;windows.cache_clear()
    C=tuple(sorted(key for key in windows(K,Q) if key[0]==103))
    F.R=R;windows.cache_clear()
    A,traces=refined(K*BOTH_R//R,Q,scan=no_scan,ell_only=269)
    rows=[]
    for (l,c,a),U in sorted(A.items()):
        lo=v.ceil_iroot((F.A+U**a-1)//U**a,c);hi=F.root(F.A//R**a,c)
        dirs=((c,a,lo,hi),(a,c,R,U))
        costs=[join(F.A,l,b,e,i,j,F.P,list_cap=16_000_000,cost_cap=-1).get('projected_pairs',0)
               for b,e,i,j in dirs]
        rows.append((min(costs),(l,c,a),U))
    return dict(exponent=q,mass_decades=k,a_keys=len(A),c_keys=C,largest=sorted(rows,reverse=True)[:4],odd_refinements=len(traces))


def delta(factor):
    """Price complementary y-oriented bands against the pinned exact Q546 receipt."""
    Q=factor*10**544
    raw=(H/'Budget132Q546SatelliteCorrected.json').read_bytes().replace(b'\r\n',b'\n')
    need(sha256(raw).hexdigest()==Q546_PIN,'Q546 exact reference changed')
    old=json.loads(raw);K=int(old['K']);K_A=int(old['K_A'])
    need(old['A_R']==R and int(old['Q'])==10**546 and K_A==K*BOTH_R//R,'reference scope')
    F.R=BASE_R;windows.cache_clear()
    need(not any(key[0]==103 for key in windows(K,Q)),'nonempty historical C census')
    F.R=R;windows.cache_clear()
    bins,_=refined(K_A,Q,scan=no_scan,ell_only=269)
    closed={tuple(row['key']):row for row in old['tests']}
    rows=[]
    for (l,c,a),U in sorted(bins.items()):
        key=(l,c,a);row=closed.get(key)
        gaps=[(R,U)] if row is None or row['power']!=a or not row['result']['excluded'] else pieces(R,U,row['lower'],row['upper'])
        cost=sum(join(F.A,l,a,c,i,j,F.P,list_cap=16_000_000,cost_cap=-1).get('projected_pairs',0) for i,j in gaps)
        rows.append(dict(key=key,gaps=gaps,projected_pairs=cost))
    return dict(factor=factor,Q=str(Q),total=sum(row['projected_pairs'] for row in rows),rows=rows)


if __name__=='__main__':
    import argparse
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--delta',type=int,nargs='+')
    args=ap.parse_args()
    if args.delta:
        for factor in args.delta: print(json.dumps(delta(factor)),flush=True)
        raise SystemExit(0)
    for k,q in SCOPES:
        try: print(json.dumps(plan(k,q)),flush=True)
        except ValueError as ex:print(json.dumps(dict(exponent=q,mass_decades=k,unresolved=str(ex))),flush=True)
