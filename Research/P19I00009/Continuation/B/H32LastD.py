"""Split final Q4/G6/P2 on the newly authenticated compulsory 30-digit prime."""
from pathlib import Path
from math import prod
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H32LastR as L
from H32G6Extra import D
from Scope import registry
B=L.B
A=D
F={1:(3,31,181,29515571,395760406127943587),2:(358166581,255963963406457476342741,1686887870590024038436791883),4:(5,4783328435249380134750133531924505148810350599305021545501764961443999456382128695671193094616067951188088182390606561,)}
PS=[1,2,4,5,6,8,9,10]


def seed():
    r={**B.setup(),B.Q:4,B.G:6,B.P:2};old=B.O.owner_registry();new=registry((HERE/'H32G6Prime.json',HERE/'H32G6ChildPrimes.json'))
    B.O.owner_registry=lambda:lambda p:new(p) or old(p)
    assert B.O.owner_registry()(D) and B.R.C.valuation(B.E.state(r)[2],D)==1 and B.E.split(r,D)==PS
    h=(*B.S3,*B.S11,*B.S33,*B.BASE,*B.QPEEL[4],*B.GPEEL[6],D,7,646981,4024507,40043070799)
    assert all(B.O.owner_registry()(p) for p in h) and prod(h[-4:])==B.R.C.sigma(B.P,2)
    assert B.R.C.sigma(B.Q,4)%prod(B.QPEEL[4])==0 and B.R.C.sigma(B.G,6)%(D*prod(B.GPEEL[6]))==0
    return r,h


def run(e,keys='TSA'):
    if e%2:
        from PaidBank import cost
        from Roles import T,S,known
        from Mixed60 import abund
        r,h=seed();assert e in PS;r[D]=e;s=[12,32,B.Q,4,B.G,6,B.P,2,D,e];f=F.get(e,());assert all(B.O.owner_registry()(p) for p in f)
        if e==1:assert 2*prod(f)==B.R.C.sigma(D,e)
        x,o,d=B.E.state(r);names=known(r,d,(*h,*f))
        if abund(r,d,names)>2:return dict(scope=s,closed=True,why='abundance')
        mapping={'T':T,'S':S,'A':D,'G':B.G,'Q':B.Q};targets=tuple(mapping[k] for k in keys)
        rec=cost(r,targets,names,details=True)
        if rec is None:return dict(scope=s,closed=False,guard='owner_options')
        return dict(scope=s,targets=targets,closed=rec[0]>B.R.B,floor=len(str(int(rec[0])))-1,why='fixed_euler')
    saved=L.seed,L.A,L.F
    L.seed,L.A,L.F=seed,D,F
    try:return L.run(e,keys)
    finally:L.seed,L.A,L.F=saved


if __name__=='__main__':
    from argparse import ArgumentParser
    import subprocess,json
    p=ArgumentParser(description=__doc__);p.add_argument('case',nargs='+');p.add_argument('--seconds',type=int,default=100);p.add_argument('--worker',action='store_true');a=p.parse_args()
    for case in a.case:
        if a.worker:
            e,*keys=case.split(':');print(json.dumps(run(int(e),*keys),sort_keys=True),flush=True)
        else:
            try:
                z=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,case,'--worker'],timeout=a.seconds)
                if z.returncode:print('OPEN guard',case,flush=True)
            except subprocess.TimeoutExpired:print('OPEN timeout',case,flush=True)
