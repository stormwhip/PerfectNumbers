"""Nine additional exact h58 primary-height cuts (joint return roles and fixed Euler)."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Cut58 import REMAIN as BASE
from Mid import P,build,verify

BEFORE=sorted(set(BASE)-{22,24,36})
ODD={5:2487,9:2410,13:2449}
EVEN={8:[390,0],12:[630,0,0],14:[0,0,0,0],16:[0,0,0],18:[0,0,0],20:[0,0,0,0]}
AFTER=[1,2,4,6,10]


def check():
    assert __debug__
    _,_,spec=build(58,2);assert set(BEFORE)<=set(spec)
    for a,expect in sorted((ODD|EVEN).items()):
        assert a in BEFORE
        z=verify(58,a,mode='first' if a%2 else 'carrier',target='pair' if a in (9,13) else 'primary')
        assert z['closed'] and z['scope']==[12,58,P,a]
        if a%2:assert z['why']=='fixed_euler' and z['floor']==expect
        else:
            assert z['free']==z['named']==z['interior']==0
            assert all(x['complete'] and x['open']==0 for x in z['carriers'])
            assert [x['stats'].get('crt',0) for x in z['carriers']]==expect
        print(json.dumps(z,sort_keys=True),flush=True)
    assert sorted(set(BEFORE)-set(ODD)-set(EVEN))==AFTER
    return dict(scope=[12,58],owner=P,remaining=AFTER,closed_heights=sorted(ODD|EVEN),whole_closed=False,
                prior_required='Cut58Next.py --check')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(check(),sort_keys=True),flush=True)
