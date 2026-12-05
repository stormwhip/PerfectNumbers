"""Cold historical h38 exact-prefix extension using tight joint pricing."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scope import H38_PARENT,H38_EXPORT,h38_frozen
from Cut38 import run as history
from H38Joint import evidence

PLAN={45364:17970716453,45471:40043070799,45472:40043070799,45557:854308671269,45559:854308671269,
      45654:1922507159,45655:1922507159,45656:1922507159,45657:1922507159}


def verify(cold):
    assert __debug__
    base=history(cold=cold)
    live=set(base['remaining']);assert set(PLAN)<live and base['closed_rows']==[45366]
    for x,_,_ in h38_frozen():
        i=x['row']
        if i not in PLAN:continue
        ans=evidence(i,(PLAN[i],),run=True)
        assert ans['closed'] and ans['interior']==ans['named']==ans['free']==0
        assert all(a['complete'] and not a['open'] for a in ans['carriers'])
        print(json.dumps(dict(ans,depth=x['depth'],seed_sha256=sha256(x['seed'].encode('ascii')).hexdigest()),sort_keys=True),flush=True)
    return dict(scope=[12,38],whole_closed=False,history_replayed=cold,parent_sha256=H38_PARENT,export_sha256=H38_EXPORT,
                closed_rows=sorted(PLAN),prior_closed=base['closed_rows'],remaining=sorted(live-set(PLAN)))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.add_argument('--fast',action='store_true');a=p.parse_args()
    print(json.dumps(verify(not a.fast),sort_keys=True),flush=True)
