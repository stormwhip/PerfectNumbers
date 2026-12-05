"""Fix h52 P2/Q2/R1 Euler row; reprice at compulsory Φ53 factor heights."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H52Tertiary import *

Z=153717609251
ES=list(range(2,37,2))
FACT={2:(110832511819,213196498087),4:(5,25931,495624757571)}


def run4(d,mode='own',fifth=None):
    assert __debug__
    r,h,q,_=B.setup(2,2);w=OWNER[2];assert 1 in E.split(r,w)
    fs=HINTS[w][1];assert R.C.sigma(w,1)==prod(fs) and all(O.owner_registry()(p) for p in fs)
    r[w]=1;assert R.C.valuation(E.state(r)[2],Z)==1 and E.split(r,Z)==ES and d in ES
    r[Z]=d;add=FACT.get(d,());assert all(O.owner_registry()(p) for p in add) and R.C.sigma(Z,d)%prod(add)==0
    h=(*h,*fs,*add);sc=[12,52,P,2,q,2,w,1,Z,d];v=Z
    if fifth is not None:
        assert d==2 and prod(add)==R.C.sigma(Z,2)
        v=add[-1];vp=E.split(r,v);assert vp==list(range(2,35,2)) and fifth in vp
        r[v]=fifth;sc.extend((v,fifth))
        if mode=='all':
            assert fifth==2
            peel=(3,19);assert all(O.owner_registry()(p) for p in peel) and R.C.sigma(v,2)%prod(peel)==0
            h=(*h,*peel)
    else:assert mode!='all'
    X,out,D=E.state(r)
    if abund(r,D,known(r,D,h))>2:return dict(scope=sc,closed=True,why='abundance')
    ts=(T,S,*( () if mode=='pair' else (P,q,Z,v) if mode=='all' else (P,q) if mode=='tight' else (P,v)))
    ts=tuple(p for p in ts if r[p]>R.C.valuation(out,p))
    bank=C.V.cost,C.V.fermat
    if mode!='pair':C.V.cost,C.V.fermat=cost,accepts
    try:return dict(scope=sc,**screen(r,ts,h,layer='first'))
    finally:C.V.cost,C.V.fermat=bank


def main():
    p=ArgumentParser(description=__doc__);p.add_argument('d',type=int,nargs='*');p.add_argument('--fifth',action='store_true');p.add_argument('--mode',choices=('pair','tight','own'),default='own');p.add_argument('--seconds',type=int,default=34);p.add_argument('--worker',action='store_true');a=p.parse_args()
    if a.worker:
        d,=a.d;print(json.dumps(run4(2 if a.fifth else d,a.mode,d if a.fifth else None),sort_keys=True),flush=True);return
    for d in a.d or (list(range(2,35,2)) if a.fifth else ES):
        cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',__file__,str(d),'--mode',a.mode,'--worker']
        if a.fifth:cmd.append('--fifth')
        try:subprocess.run(cmd,check=True,timeout=a.seconds)
        except subprocess.TimeoutExpired:print(json.dumps(dict(d=d,status='TIMEOUT')),flush=True)
        except subprocess.CalledProcessError:print(json.dumps(dict(d=d,status='GUARD')),flush=True)


if __name__=='__main__':main()
