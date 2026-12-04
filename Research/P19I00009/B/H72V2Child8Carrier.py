"""Single-representative carrier screen for exact h72 primary 2 secondary 8."""
import json,sys
from bisect import bisect_left,bisect_right
from collections import Counter
from itertools import product
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H72V2Child8 import authenticated_state
from H72V4Free import compute as base
from Domain import R
from Linear import crt
from LargeOrder import lift
from PairedPrice import root


def run():
    assert __debug__
    rows,ts,_,owners=authenticated_state()
    _,gaps,raw,F,blocks=base(carrier=True,state=(rows,ts,owners))
    assert [d for ((_,d,_),_) in blocks]==[13,73,9]
    (_,d,Z),f=blocks[0]; assert Z%d
    U=R.B//(F//(Z*f)); Qcap=R.B//F
    vals=[[p**j for j in range(g+1)] for p,g in zip(ts,gaps)]
    assert min(ts)>U.bit_length()+1
    env={};pairs=0;other=0
    for j in product(*(range(g+1) for g in gaps)):
        M=vals[0][j[0]]*vals[1][j[1]]*vals[2][j[2]]
        q=max(5,2*M-1)
        if q>Qcap or raw*q>R.B*M*M:continue
        lo=2*q*q*raw/(3*R.B*M*M); hi=(3*U-1)//(2*q*q)
        low=lo.numerator//lo.denominator+1
        if low>hi:continue
        for a,b in product(range(gaps[0]-j[0]+1),range(gaps[2]-j[2]+1)):
            A=vals[0][a]*vals[2][b]; stop=gaps[1]-j[1]+1
            l=bisect_left(vals[1],(low+A-1)//A,0,stop)
            h=bisect_right(vals[1],hi//A,0,stop)
            for v in range(l,h):
                i=(a,v,b);H=A*vals[1][v];pairs+=1
                if not (2*q*H>3*Z and U//q//Z<H):
                    other+=1;continue
                env[i]=min(q,env.get(i,q))
    assert (pairs,other,len(env))==(2294,0,141)
    stat=Counter(); survivors=[];work=0
    for ids,q in sorted(env.items()):
        mods=[p**v for p,v in zip(ts,ids) if v]
        active=[(p,v) for p,v in zip(ts,ids) if v]
        # qW<=U; W>Z implies e>v_r(Z). Thus r<=U/(qZ) as well.
        bound=U//q//Z
        W=U//q
        assert active
        # r is a nonramified factor of Phi13(T), so r>=27.
        opts=[[(a,lift(p,a,v)) for a in range(3,W.bit_length()+2,2)
               if (p-1)%a==0 and pow(27,a-1)<=W] for p,v in active]
        for shape in product(*opts):
            from math import lcm
            e=lcm(*(a for a,_ in shape))-1
            if pow(27,e)>W:continue
            cap=min(bound,root(W,e));stat['order_shapes']+=1
            # Walk residues only as long as the least nonnegative partial
            # representative is within the size bound. Strict global work cap.
            partial=[(0,1)]
            for mod,(_,rs) in zip(mods,shape):
                next_=[]
                for x,m in partial:
                    for y in rs:
                        work+=1
                        if work>250000:return dict(status='CAP',work=work,stats=stat)
                        r=crt(x,m,y,mod)
                        if r<=cap:next_.append((r,m*mod))
                partial=next_
            for r,m in partial:
                assert bound<m
                stat['least_residues']+=1
                if r>=27 and r%13==1 and r%2 and Z%r==0:
                    survivors.append((ids,r))
    return dict(status='COMPLETE',work=work,stats=stat,remaining=survivors,closed=not survivors)

if __name__=='__main__': print(json.dumps(run()),flush=True)
