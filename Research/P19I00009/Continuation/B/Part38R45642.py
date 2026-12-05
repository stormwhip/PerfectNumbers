"""Cold four-target exclusion of two h38 historical prefixes 45640 and 45642."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H38Joint import evidence,OWNERS
from Scope import h38_frozen,H38_PARENT,H38_EXPORT


def verify():
    assert __debug__
    closed_rows=[45640,45642]
    for i,pairs,qcuts in ((45640,[0,0,800251,0],34),(45642,[0]*4,59)):
        x,=(x for x,_,_ in h38_frozen() if x['row']==i)
        z=evidence(i,(OWNERS[0],OWNERS[-1]),run=True,extra=True)
        assert z['closed'] and z['free']==z['interior']==z['named']==0 and z['pairs']==pairs and z['qcuts']==qcuts
        assert all(a['complete'] and not a['open'] for a in z['carriers'])
        print(json.dumps(dict(z,depth=x['depth'],seed_sha256=sha256(x['seed'].encode('ascii')).hexdigest()),sort_keys=True),flush=True)
    return dict(scope=[12,38],whole_closed=False,parent_sha256=H38_PARENT,export_sha256=H38_EXPORT,
                closed_rows=closed_rows,remaining=[45627],prior_required='Part38More.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
