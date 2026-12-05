"""Cold disjoint h38 price cuts after the authenticated Part38 remainder."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scope import H38_PARENT,H38_EXPORT,h38_frozen
from H38Joint import evidence,OWNERS
from Part38 import PLAN as PRIOR

L=OWNERS[-1]
PLAN={45361:(L,True),45468:(L,True),45469:(L,False),45550:(L,True),45551:(L,True),45554:(854308671269,False),
      45643:(1922507159,True),45644:(1922507159,False),45645:(1922507159,False)}


def verify():
    assert __debug__
    rows=list(h38_frozen());assert len(rows)==22
    live={x['row'] for x,_,_ in rows}-set(PRIOR)-{45366};assert len(live)==12 and set(PLAN)<live
    for x,_,_ in rows:
        i=x['row']
        if i not in PLAN:continue
        p,extra=PLAN[i];ans=evidence(i,(p,),run=True,extra=extra)
        assert ans['closed'] and ans['interior']==ans['named']==ans['free']==0
        assert all(a['complete'] and not a['open'] for a in ans['carriers'])
        print(json.dumps(dict(ans,depth=x['depth'],seed_sha256=sha256(x['seed'].encode('ascii')).hexdigest()),sort_keys=True),flush=True)
    return dict(scope=[12,38],whole_closed=False,parent_sha256=H38_PARENT,export_sha256=H38_EXPORT,
                closed_rows=sorted(PLAN),remaining=sorted(live-set(PLAN)),prior_required='Part38.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
