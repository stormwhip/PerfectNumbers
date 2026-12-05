"""Cover every exponent after the four-square prefix; retain no anonymous Euler gap."""
import json,sys
from pathlib import Path
from math import prod
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import H42FourthPowerLow as D
K=D.K

def check():
    r,s,h,p=D.setup();ax=K.Z.exact_split(r,p,[1,2,4,5,6,8,9,10,12,13,14,16,17,18]);kids=[]
    for e in ax['spectrum']:
        w={**r,p:e};ss=s+[p,e]
        if e in D.FS:kids.append(D.check(e))
        elif e==1:
            fs=(2,7,8630201,1896047,28027003);q=854308671269;assert prod(fs)==p+1 and all(K.H.O.owner_registry()(v) for v in fs);sub=K.Z.exact_split(w,q,list(range(2,35,2)));low=[K.Z.close_leaf({**w,q:j},ss+[q,j],(*h,*fs,q)) for j in sub['spectrum']];assert all(v['closed'] for v in low);kids.append(dict(scope=ss,split=sub,leaves=low,closed=True))
        else:kids.append(K.Z.close_leaf(w,ss,h))
    assert [v['scope'] for v in kids]==[s+[p,e] for e in ax['spectrum']] and all(v['closed'] for v in kids);return dict(scope=s,split=ax,leaves=kids,closed=True)

if __name__=='__main__':print(json.dumps(check()))
