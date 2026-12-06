"""Independent low-three scopes for the inherited exact four-target price."""
import argparse
from functools import cache
import json
from math import prod
from pathlib import Path
import sys

H=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(H/'Continuation/Lead'))
from R6FourPrices import E, FACTORS, mandatory_five, tighten, guard, census, Fraction
from R6Replay import power

# This recurrence extends the inherited v3=18 price. The optional fourth
# coordinate imposes the exact shared 19 cap instead of just a per-row cap.
# Every row is paid at most once, and the complete CRT windows are reused.
PLAN = {
    6: ((701,65536,{22:2411,42:2592}),(1801,262144,{18:2412})),
    12: ((701,65536,{18:2423,42:2619}),),
    16: ((701,65536,{16:2420,42:2686}),),
}


CAPPED={6:{90:3100},12:{90:3132},16:{12:2404}}


def check(h,es,L,K,penalties=(0,2000,4000,8000),*,cap19=False):
    assert __debug__ and h in PLAN
    E.FACTORS[h]=FACTORS[h]
    axis,=mandatory_five((h,))
    assert axis['scope']==[18,1,h] and axis['owner']==5 and set(es)<=set(axis['open'])

    def combine(P,fixed,bans,L,X,D,U,parity,gaps,J,A,ps,named):
        H19,C=gaps[19],gaps[5]
        refined=tighten(P,fixed,D,parity,parity,U,bans,(p for p in ps if p<L))
        assert refined is not None
        bans,mins,_=refined
        cap=P.B//X
        bs,_=census(cap,J,H19,A,C,L,K,D,U)
        @cache
        def den(j,a,c,b=0):return (P.T**j*L**a*K**c*19**b)**4
        caps=(J,A,C,H19) if cap19 else (J,A,C)
        def state(v,b):return (*v,b) if cap19 else v
        def charge(w,b):return Fraction(w*w,1 if cap19 else 19**(4*b))
        sig=P.R.C.sigma
        ar=fixed|mins
        mass=prod(Fraction(sig(q,t),q**t) for q,t in ar.items())
        fresh=[q for q in ps if 2<q<3000 and q not in ar and q not in bans]
        mods=tuple(q**(t+1) for q,t in gaps.items())
        dp={(0,)*len(caps):Fraction(1)}

        def merge(before,col,optional):
            after=before.copy() if optional else {}
            for v,z in before.items():
                for w,c in col.items():
                    key=tuple(a+b for a,b in zip(v,w))
                    if all(k<=n for k,n in zip(key,caps)):
                        val=z*c
                        if key not in after or val<after[key]:after[key]=val
            return after

        for p,u in mins.items():
            w=p**u
            lim=U*p**parity.get(p,0)
            col={}
            other=mass/Fraction(sig(p,u),w)
            while w<=lim:
                y=sig(p,u)
                v=P.return_t(p,u),P.return_3(p,u),P.val(y,5)
                b=P.val(y,19)
                if all(i<=n for i,n in zip(v,caps)) and b<=H19 and all(y%q for q in (*bans,*mods)):
                    if other*Fraction(y,w)*prod(Fraction(q*q+q+1,q*q) for q in fresh if y%q==0)<=2:
                        k=state(v,b);value=charge(w,b);col[k]=min(col.get(k,value),value)
                u+=2;w*=p*p
            dp=merge(dp,col,False)
        assert dp
        start=dp
        cols=[]
        ok=guard(P,fixed,mins,bans,ps)
        for p in sorted(bs-fixed.keys()-mins.keys()-set(bans)):
            u=2;w=p*p;lim=U if D%p else cap;d=p-1;col={}
            while w<=lim:
                j=P.return_t(p,u);a=P.return_3(p,u)
                b=P.val(u+1,19) if p%19==1 else P.val(sig(p,u),19) if power(p,u+1,19)==1 else 0
                c=P.val(u+1,5) if p%5==1 else 0
                v=(j,a,c)
                if all(i<=n for i,n in zip(v,caps)) and b<=H19 and w*w<den(*v)*19**(4*b):
                    if all(power(p,u+1,q*d)!=1 for q in (*bans,*mods)) and ok(p,u):
                        k=state(v,b);value=charge(w,b);col[k]=min(col.get(k,value),value)
                u+=2;w*=p*p
            if col:cols.append((p,col))
        from H1AbundanceBudget import costs
        scale=10**10; budget,charge=costs(P,fixed,mins,scale)
        answer=Fraction(0)
        for penalty in penalties:
            dp=start
            for p,opts in cols:
                a=1<<(penalty*charge(p)//scale)
                col={v:w*a for v,w in opts.items() if w*a<den(*v)}
                if col:dp=merge(dp,col,True)
            factor=Fraction(19**(4*H19)*K**(4*C),1<<(penalty*budget//scale))
            answer=max(answer,min(w/den(*v) for v,w in dp.items())*factor)
        return answer

    return E.run(h,list(es),cutoff=L,combine=combine)


def verify(h):
    out=[]
    for L,K,es,cap19 in [*(tuple(v)+(False,) for v in PLAN[h]),(701,65536,CAPPED[h],True)]:
        z=check(h,es,L,K,cap19=cap19)
        assert z['scope']==[18,1,h] and z['cutoff']==L
        got=[(row['v5'],row['lower_floor'],row['closed']) for row in z['results']]
        assert got==[(e,floor,True) for e,floor in es.items()]
        out.extend(dict(scope=[18,1,3,h,5,row['v5']],cutoff=L,scale=K,**row) for row in z['results'])
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('h',type=int,choices=tuple(PLAN))
    print(json.dumps(verify(p.parse_args().h),sort_keys=True),flush=True)
