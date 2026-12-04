"""Exact return-size projection for compulsory anonymous exterior emitters."""
from bisect import bisect_left,bisect_right
from itertools import product
from math import prod
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import R
from H72V4Free import compute as base


def compute(*, state=None, block_count=2):
    targets,gaps,raw,F,blocks=base(carrier=True,state=state)
    assert len(blocks)==block_count and all(f>=1 for (_,_,Z),f in blocks)
    released=prod(Z*f for (_,_,Z),f in blocks)
    assert F%released==0
    hold_all=R.B//(F//released)
    # q and its emitter occupy different roles: q is exterior to all fixed
    # demand, while the emitter has exactly one possible carrier because the
    # peeled block products are pairwise coprime (checked in base).
    Qcap=R.B//F
    powers=[[p**a for a in range(g+1)] for p,g in zip(targets,gaps)]
    out=[]
    for (p,d,Z),f in blocks:
        # Hold out only the emitter's own whole block and its parity top-up.
        U=R.B//(F//(Z*f))
        coords=set();env={};pair_count=0;single=0;big_count=0
        for js in product(*(range(g+1) for g in gaps)):
            M=powers[0][js[0]]*powers[1][js[1]]*powers[2][js[2]]
            q0=max(5,2*M-1)
            if q0>Qcap or raw*q0>R.B*M*M:continue
            comp=2*q0*q0
            threshold=raw*comp/(3*R.B*M*M)
            lo=threshold.numerator//threshold.denominator+1
            hi=(3*U-1)//comp
            hi_hold_both=(3*hold_all-1)//comp
            if hi_hold_both<lo:continue
            e=gaps[1]-js[1]+1
            for i,w in product(range(gaps[0]-js[0]+1),range(gaps[2]-js[2]+1)):
                A=powers[0][i]*powers[2][w]
                a=bisect_left(powers[1],(lo+A-1)//A,0,e)
                g=bisect_right(powers[1],hi_hold_both//A,0,e)
                big_count+=max(0,g-a)
                h=bisect_right(powers[1],hi//A,0,e)
                if h<=a:continue
                coords.add(js);pair_count+=h-a
                for b in range(a,h):
                    key=(i,b,w);H=A*powers[1][b]
                    if 2*q0*H>3*Z and U//q0//Z<H:single+=1
                    env[key]=min(q0,env.get(key,q0))
        out.append(dict(block=[p,d,len(str(Z))-1],pairs=pair_count,coords=len(coords),single=single,
                        held_both_pairs=big_count,merged=len(env),remaining_coords=sorted(coords)))
    return dict(gaps=gaps,carrier=out,exterior_carrier_closed=not any(z['pairs'] for z in out))

if __name__=='__main__':
    assert __debug__
    z=compute()
    assert z['exterior_carrier_closed'] and all(t['held_both_pairs']==1039 for t in z['carrier'])
    print(json.dumps(z),flush=True)
