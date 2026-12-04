"""Uniform no-three v5 tail and near-boundary union, leaving exactly evens 2..130."""
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H1ZeroFiveAxisReplay import cover
from H1ZeroEnvelope import analysis
from H1ZeroNear140 import run as near


def run(check=False):
    assert __debug__
    old=cover()['remaining']; assert len(old)==172
    ec={e for e in old if e>=140}
    er=set(old)-ec
    assert len(ec)==103 and er==set(range(2,140,2))
    if check:
        z=analysis()
        assert z['scope']==[18,1,0] and z['axis']=='v5' and z['parent']==old
        assert z['work']==3757 and z['rebate_bases']==8 and z['discounted_bases']==5
        assert set(z['closed'])==ec and set(z['remaining'])==er
    w=near(check)
    assert w['scope']==[18,1,0] and w['parent']==old
    extra=set(w['closed'])-ec; assert extra=={132,134,136,138}
    closed=ec|extra; remaining=set(old)-closed
    assert len(closed)==107 and remaining==set(range(2,132,2))
    return dict(scope=[18,1,0],axis='v5',parent=old,closed=sorted(closed),remaining=sorted(remaining),
                uniform_closed=sorted(ec),near_new_closed=sorted(extra))


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--check',action='store_true')
    print(json.dumps(run(a.parse_args().check),sort_keys=True,separators=(',',':')))
