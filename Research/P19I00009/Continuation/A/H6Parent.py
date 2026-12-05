"""Authenticate original rows and inherited bans in a clean stock namespace."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Scout import V,registry,seed,local_seed,replay_bans


def parent(anchor,x):
    assert __debug__ and replay_bans()['whole_h6_forbids']==5
    B,r=V._seed(local_seed(seed(anchor,x)),registry());assert B==10**2400
    ar=V._arithmetic(r);assert not ar.conflict and ar.x*ar.d<=B
    return dict(seven_implies_v3_two=replay_bans()['conditional']=='7 excluded when 3^4 | N; if 7 | N then 3^2 || N',scope=[2,6,anchor,719850697 if anchor==2 else 47,x],rows=r.exact,bans=sorted(r.ban))


if __name__=='__main__':print(json.dumps(parent(*map(int,sys.argv[1:]))))
