"""Strict scaled joint-price cuts at low positive 3-heights, separate from forests."""
import argparse
import json
from pathlib import Path
import sys

H=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(H/'Continuation/Lead'))
from H1ScaledPositive import run,weighted

PLAN={6:(2101,65536,{30:2415,36:2490}),12:(2101,65536,{22:2406,30:2466,36:2543}),
      16:(701,4096,{18:2426,30:2471,36:2532})}
HIGH={
    6:(1301,16384,{40:2470,46:2525,52:2580,58:2635,60:2656,66:2756,
                  78:2817,82:2854,100:3018,102:3065,106:3096}),
    12:(1301,16384,{40:2523,46:2577,52:2632,58:2687,60:2707,66:2809,
                   78:2869,82:2906,100:3070,102:3117,106:3148}),
    16:(701,125,{40:2431,46:2460,52:2490,58:2519,60:2531,66:2607,
                78:2617,82:2636,100:2724,102:2763,106:2777}),
}


def verify(h,high=False):
    assert __debug__
    L,K,expected=(HIGH if high else PLAN)[h]
    z=run(L,list(expected),height=h,stronger=weighted(K))
    assert z['scope']==[18,1,h] and z['cutoff']==L
    assert [r['v5'] for r in z['results']]==list(expected)
    assert all(r['closed'] is True and r['lower_floor']==expected[r['v5']] for r in z['results'])
    return dict(scope=[18,1,3,h],closed_exact_scopes=[[18,1,3,h,5,e] for e in expected],
                cutoff=L,scale=K,results=z['results'])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('h',type=int,choices=tuple(PLAN))
    p.add_argument('--high',action='store_true')
    a=p.parse_args()
    print(json.dumps(verify(a.h,a.high),sort_keys=True),flush=True)
