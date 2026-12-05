"""Cold exact h52 tertiary reductions, including the fixed Euler Q2/R1 branch."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H52Tertiary import OWNER,SPEC,run,P
from H52Q2Euler import run4,Z,ES,FACT
from H58Fourth import NEW

DEEP={2:{1,2,4,6,8,10},8:{2}}


def verify():
    assert __debug__
    q=40043070799;rs=OWNER[2];sc=[12,52,P,2,q,2,rs,1]
    for d in ES[1:]:
        z=run4(d);assert z['scope']==[*sc,Z,d] and z['closed'];print(json.dumps(z,sort_keys=True),flush=True)
    v=FACT[2][-1]
    for f in range(2,35,2):
        z=run4(2,'all' if f==2 else 'own',fifth=f);assert z['scope']==[*sc,Z,2,v,f] and z['closed']
        if f==2:assert z['floor']==2417 and len(z['targets'])==6
        print(json.dumps(z,sort_keys=True),flush=True)
    done={2:{1},8:set()}
    for b in (2,8):
        for c in SPEC[b]:
            if c in DEEP[b]:continue
            m='own' if (b==2 and c in (12,14,16,18,20,22)) or (b,c) in ((8,4),(8,6)) else 'tight' if b==8 and c in (1,8,10,12,16) else 'carrier'
            z=run(b,c,m);assert z['scope']==[12,52,P,2,q,b,OWNER[b],c] and z['closed'];done[b].add(c)
            print(json.dumps(z,sort_keys=True),flush=True)
    z=run(2,10,d=2);assert z['closed'] and z['scope'][:8]==[12,52,P,2,q,2,rs,10]
    print(json.dumps(z,sort_keys=True),flush=True);done[2].add(10)
    for d in (1,2,4,5,6):
        z=run(2,8,d=d);assert z['closed'] and z['scope']==[12,52,P,2,q,2,rs,8,NEW[8][0][-1],d]
        print(json.dumps(z,sort_keys=True),flush=True)
    done[2].add(8)
    left={b:sorted(set(SPEC[b])-done[b]) for b in done};assert left=={2:[2,4,6],8:[2]}
    return dict(scope=[12,52,P,2],whole_closed=False,secondary_remaining=[2,8],
                tertiary_remaining=left,tertiary_closed={b:sorted(s) for b,s in done.items()},prior_required='Close52Q4.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
