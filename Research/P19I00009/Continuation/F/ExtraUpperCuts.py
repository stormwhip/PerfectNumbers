"""Five h40 heights, one h8 height, and four f18 ordinary branch heights."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from FactorAxes import H26Banks as H,close_leaf
from H26 import E


def check(f,k):
    p,cut={(12,40):(H.P,[17,18,20,21,22]),(12,8):(101704394863,[36]),(18,2):(206803,[40,42]),(18,4):(13299301,[28,30])}[f,k]
    r={19:30,H.R.T:f,H.R.SECOND[f]:k};_,h=H.setup();assert set(cut)<=set(E.split(r,p))
    leaves=[close_leaf({**r,p:e},[f,k,p,e],(*h,p,16427,2879327920921,10547564603406781,82903)) for e in cut];assert all(w['closed'] for w in leaves)
    return dict(scope=[f,k],owner=p,excluded=cut,leaves=leaves)


if __name__=='__main__':print(json.dumps(check(*map(int,sys.argv[1:]))))
