"""Cold exact cover of h60 Q4/R2 and h60 Q2/R4,6,8; leaves Q2/R2 only."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H60Deep import run,spectrum,W,C,AFTER

PLAN={(4,2):(2003590789724758156981804477,[1,2,4,5,6,8,9,10,12]),
      (2,4):(5139030800958085467391,[2,4,6,8,10,12,14,16]),
      (2,6):(17927599992695293012731085413530644227188758717,[1,2,4,5,6]),
      (2,8):(592164522776824104838321676174832604364194603135337243700457,[1,2,4,5])}


def verify():
    assert __debug__ and {q:sorted(rs) for q,rs in AFTER.items()}=={2:[2,4,6,8],4:[2]}
    for (q,r),(w,hs) in PLAN.items():
        assert spectrum(q,r)==(w,hs)
        base=[12,60,W.P,2,W.Q[2],q,C[q],r,w]
        for h in hs:
            if (q,r,h)==(2,4,2):continue
            mode='pair' if h%2 else 'tight' if (q,r,h)==(4,2,2) else 'carrier'
            z=run(q,r,h,mode=mode);assert z['scope']==[*base,h] and z['closed']
            if mode=='tight':
                assert z['pairs']==[115970,0,0] and z['qcuts']==22
                assert [x['stats'].get('crt',0) for x in z['carriers']]==[3714,0,0]
            print(json.dumps(z,sort_keys=True),flush=True)
        if (q,r)==(2,4):
            for u in (2,4,6,8):
                z=run(q,r,2,u);assert z['scope']==[*base,2,18582299755204921664728544255772871,u] and z['closed']
                print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,60],whole_closed=False,secondary_remaining=[2],tertiary_remaining={2:[2]},
                closed_tertiary={2:[4,6,8],4:[2]},fourth_spectra={f'{q}:{r}':[w,hs] for (q,r),(w,hs) in PLAN.items()},
                prior_required=['H60LatticeMore.py 2 --check','H60LatticeMore.py 4 --check'])


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
