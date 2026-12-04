"""Independent bounded third-owner h60 checks under P2/Q2, P2/Q4 and P2/Q8."""
import argparse,json,sys,subprocess
from pathlib import Path
from math import gcd,prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Mid import P,Q,build
from Scope import E,R,O
from Roles import T,S,known,screen
from H72V2High import reserve
from Mixed60 import abund
import Carrier
from Part60Tight import AFTER

ACCEPTED={2:(1,5,9,13,17,20,21,22,24,25,26,28,29,30),
          4:(10,12,14,16,17),8:(1,5,9,13,14,16,17,18,20,21,22,24,25)}
RESIDUAL={2:[2,4,6,8,10,12,14,16,18],4:[1,2,4,5,6,8,9,13],8:[2,4,6,8,10,12]}

C={2:3531409562053,4:1973499616798736848621,8:3531409562053}
N=45680782032831108670831
W=(52807,3184471,7963849)
FACT={C[2]:{1:(2,11,1585009,101273),2:(3,7,13,N),4:(38371,305761,232571),
            5:(2,3,7,11,13,613,1585009,101273)},
      C[4]:{1:(2,31,7459,50840243,83937713),2:(3,7),4:(5,573851),
            5:(2,3,7,31,7459,78021607),6:(43,281,435037,5176459)}}


def initial(b):
    assert __debug__ and b in C
    r,hints,_=build(60,2,b);q=C[b]
    assert O.owner_registry()(q) and R.C.valuation(E.state(r)[2],q)==1
    return r,hints,q,E.split(r,q)


def verify(b,c,mode='primary'):
    r,hints,q,spec=initial(b);assert c in spec
    reg=O.owner_registry(); f=prod(W)
    assert all(reg(p) for p in W) and (N-1)%f==0 and f*f>N
    assert all(any(pow(a,N-1,N)==1 and gcd(pow(a,(N-1)//p,N)-1,N)==1 for a in range(2,12)) for p in W)
    prime=lambda p:reg(p) or p==N
    O.owner_registry=lambda:prime
    sig=R.C.sigma(q,c)
    factors=FACT[q].get(c,());assert all(prime(p) for p in factors) and sig%prod(factors)==0
    if c==1 or q==C[2] and c==2:assert sig==prod(factors)
    r[q]=c;X,out,D=E.state(r);hs=tuple(set(hints)|set(factors));names=known(r,D,hs)
    info=dict(scope=[12,60,P,2,Q[2],b,q,c])
    if abund(r,D,names)>2:return dict(info,closed=True,why='abundance')
    if c%2==0:
        z=reserve(r,names)
        if z['closed']:return dict(info,why='size_or_empty',**z)
    if mode=='weak':return dict(info,closed=False,raw_floor=len(str(X*D))-1)
    targets=(T,S,*( () if mode=='pair' else (P,) if mode in ('primary','carrier') else (q,) if mode=='third' else (P,Q[2])))
    targets=tuple(p for p in targets if r[p]>R.C.valuation(out,p))
    if mode!='carrier':return dict(info,**screen(r,targets,hs,layer='first'))
    data=Carrier.output(r,targets,names)
    env,pairs,free,trials,cuts=Carrier.project(data)
    res=[Carrier.carrier(data,j,col,budget=350000) for j,col in enumerate(env)] if not free else []
    return dict(info,free=len(free),named=len(data['named_open']),interior=len(data['interior']),pairs=pairs,
                qcuts=cuts,carriers=[{k:v for k,v in x.items() if k!='remaining'} for x in res],
                closed=not (free or data['named_open'] or data['interior'] or any(not x['complete'] or x['open'] for x in res)))


def accepted():
    claims={}
    assert set(ACCEPTED)==set(AFTER)
    for b,cut in ACCEPTED.items():
        _,_,q,es=initial(b)
        assert sorted(set(es)-set(cut))==RESIDUAL[b]
        for c in cut:
            z=verify(b,c)
            assert z['closed'] and z['scope']==[12,60,P,2,Q[2],b,q,c]
            print(json.dumps(z,sort_keys=True),flush=True)
        claims[b]=dict(tertiary_owner=q,spectrum=es,closed_heights=list(cut),remaining=RESIDUAL[b])
    return dict(scope=[12,60,P,2],status='OPEN',whole_closed=False,secondary_owner=Q[2],secondary_remaining=list(AFTER),
                children=claims,prior_required='Part60Tight.py --check')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('b',type=int,nargs='?',choices=C);p.add_argument('e',type=int,nargs='*')
    p.add_argument('--accepted',action='store_true')
    p.add_argument('--seconds',type=int,default=12);p.add_argument('--mode',choices=('weak','pair','primary','third','both','carrier'),default='primary')
    p.add_argument('--worker',action='store_true');p.add_argument('--check',action='store_true');a=p.parse_args()
    if a.accepted:
        assert a.b is None and not a.e
        print(json.dumps(accepted(),sort_keys=True),flush=True);return
    if a.b is None:p.error('secondary height required unless --accepted')
    if a.worker:
        c,=a.e;z=verify(a.b,c,a.mode);print(json.dumps(z),flush=True)
        if a.check:assert z['closed']
    else:
        _,_,q,es=initial(a.b);assert set(a.e)<=set(es)
        print(json.dumps(dict(scope=[12,60,P,2,Q[2],a.b],owner=q,spectrum=es)),flush=True)
        for e in a.e or es:
            cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(a.b),str(e),'--worker','--mode',a.mode]
            if a.check:cmd.append('--check')
            try:subprocess.run(cmd,check=True,timeout=a.seconds)
            except subprocess.TimeoutExpired:
                if a.check:raise
                print(json.dumps(dict(scope=[12,60,P,2,Q[2],a.b,q,e],status='TIMEOUT')),flush=True)


if __name__=='__main__':main()
