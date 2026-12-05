"""Additional h30 owner-chain checks without modifying the frozen scoped engine."""
from argparse import ArgumentParser
from pathlib import Path
from math import prod
import json,sys,subprocess
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H30Joint as X
from Scope import registry
from Roles import known,T,S
from H30Impossible import fixed_owner_impossible

B=X.B;A=X.A;P=B.P
J=max(B.F[2]); I=max(X.JF[2,4]);I6=max(X.JF[2,6]);Q=X.Q[2]; K=max(X.QF[2,1]); L2=max(X.KF[2,1,2]);L4=max(X.KF[2,1,4]);L6=max(X.KF[2,1,6]);
F={A:{1:X.F[1],2:X.F[2],12:X.PART[12]},P:{2:B.F[2]},J:{2:X.JF[2,2],4:X.JF[2,4],6:X.JF[2,6],10:X.JF[2,10],12:(1483,12923)},Q:{1:X.QF[2,1],6:X.QF[2,6]},K:{k:X.KF[2,1,k] for k in (2,4,6)},L2:{2:(3,3483451501,2402965154277357948566985054660635509421753490962269)},L4:{2:(7,27817,35479681)},L6:{2:(283,3163,294092462593)},I6:{2:X.IF[2,6,2]},I:{2:X.IF[2,4,2],6:(43,281,435037,5176459,305379130841)}}
M2=max(F[L2][2]);F[M2]={2:(3,39619,317972383,1459046310193594770159781,104715676701434369617339818324841217936877516308165032317551797021)}


def case(pairs,keys,extra=None,certs=()):
    assert __debug__ and pairs and pairs[0][0]==A
    old=B.O.owner_registry
    original_cost=B.C.V.cost;original_fermat=B.C.V.fermat
    try:
        r=X.setup();check=B.O.owner_registry();g=registry(tuple(HERE/f for f in certs));auth=lambda p:g(p) or check(p);B.O.owner_registry=lambda:auth
        z=[12,30];hints=[*B.BASE,*X.ROOT];c=B.R.C
        for p,e in pairs:
            assert p not in r and auth(p);before=B.E.state(r)[2];v=c.valuation(before,p)
            assert v>0 and e in B.E.split(r,p)
            r[p]=e;z.extend((p,e));f=(*F.get(p,{}).get(e,()),*(extra or {}).get((p,e),()))
            assert c.sigma(p,e)%prod(f)==0 and all(auth(q) for q in f)
            hints.extend(f)
        x,out,d=B.E.state(r);n=known(r,d,hints)
        if X.abund(r,d,n)>2:return dict(scope=z,closed=True,why='abundance')
        fixed=any(v%2 for v in r.values())
        if fixed:
            dead=fixed_owner_impossible(r,n)
            if dead is not None:return dict(scope=z,closed=True,why='fixed_euler_owner_impossible',**dead)
        else:
            y=X.reserve(r,n)
            if y['closed']:return dict(scope=z,why='reserve',**y)
        out=dict(scope=z,closed=False,targets=list(keys));assert set(keys)<=r.keys()
        B.C.V.fermat=X.accepts;raw=X.cost(r,tuple(keys),n,details=True)
        if raw is None:return dict(out,guard='owner_options')
        floor=len(str(int(raw[0]/raw[1])))-1
        if fixed:return dict(out,floor=floor,why='fixed_euler',closed=raw[0]>B.R.B)
        if raw[0]<=B.R.B*raw[1]:return dict(out,floor=floor,guard='nonlinear')
        def memo(a,b,c=(),*,details=False):
            assert a==r and b==tuple(keys) and tuple(c)==tuple(n) and details
            return raw
        B.C.V.cost=memo
        data=B.C.output(r,tuple(keys),n);env,pairs,free,_,cuts=B.C.project(data)
        scan=[] if free or data['named_open'] or data['interior'] else [B.C.carrier(data,j,w) for j,w in enumerate(env)]
        return dict(out,floor=floor,pairs=pairs,qcuts=cuts,free=len(free),named=len(data['named_open']),interior=len(data['interior']),
                 carriers=[{k:v for k,v in a.items() if k!='remaining'} for a in scan],
                 closed=not(free or data['named_open'] or data['interior'] or any(not a['complete'] or a['open'] for a in scan)))
    finally:
        B.O.owner_registry=old
        B.C.V.cost=original_cost;B.C.V.fermat=original_fermat


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--seconds',type=int,default=60);p.add_argument('--worker',action='store_true');p.add_argument('cases',nargs='+');a=p.parse_args()
    names=dict(A=A,P=P,J=J,I=I,Q=Q,K=K,T=T,S=S)
    for s in a.cases:
        if a.worker:
            row,ks,*fixture=s.split(':');env=dict(names)
            pairs=[]
            for item in row.split(','):
                k,v=item.split('=');e=int(v)
                if k=='L':n=max(X.KF[2,1,pairs[-1][1]])
                elif k=='M':n=max(F[pairs[-1][0]][pairs[-1][1]])
                else:n=names.get(k) or int(k)
                pairs.append((n,e));env[k]=n
            print(json.dumps(case(pairs,tuple(env[k] for k in ks),certs=fixture),sort_keys=True),flush=True)
        else:
            try:
                z=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,'--worker',s],timeout=a.seconds)
                if z.returncode:print('OPEN guard',s,flush=True)
            except subprocess.TimeoutExpired:print('OPEN timeout',s,flush=True)
