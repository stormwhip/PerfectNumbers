"""Cold exact primary-owner exclusions in f12/h58, under no new bans."""
import argparse
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Mid import P, build, verify

FIXED={17:2920,21:3012,25:3174,29:3381,33:3448}
PAIR={26:(2600,558,0),28:(2580,582,24),30:(2600,558,0),32:(2678,452,0),34:(2684,440,0)}
REMAIN=(1,2,4,5,6,8,9,10,12,13,14,16,18,20,22,24,36)


def check():
    assert __debug__
    _,_,spectrum=build(58,2)
    assert len(spectrum)==27 and not set(FIXED)&set(PAIR)
    verified=set()
    for a in sorted(FIXED.keys()|PAIR.keys()):
        assert a in spectrum
        z=verify(58,a,target='primary' if a in FIXED else 'pair')
        assert z['scope']==[12,58,P,a] and z['closed']
        if a in FIXED:
            assert z['why']=='fixed_euler' and z['nonlin_floor']==FIXED[a]
        else:
            f,n,w=PAIR[a]
            assert z['nonlin_floor']==f and z['price_coordinates']==n
            assert z['interior']==z['exterior']==0
            assert sum(b.get('squared_cuts',0) for b in z['interior_stats'])==w
        verified.add(a);print(json.dumps(z,sort_keys=True),flush=True)
    residual=sorted(set(spectrum)-verified)
    assert residual==list(REMAIN) and len(verified)==10
    return dict(scope=[12,58],status='OPEN',whole_closed=False,owner=P,spectrum=spectrum,
                closed_heights=sorted(verified),remaining=residual)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--check',action='store_true',required=True)
    p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
