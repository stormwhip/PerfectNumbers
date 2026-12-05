"""Exact disjoint partition for the h48 primary square, secondary square only."""
from argparse import ArgumentParser
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from functools import cache
import json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from H48Q2Price import ROOT,THIRD,root,paid,fourth,descendant,price,bound
SCAN=350000
R_AXIS=[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32,33,34]
DIRECT={1,5,8,9,13,14,17,21,25,26,29,33,34}
LOW=(2,4,6,10)

@cache
def data():
    r,_,ax=root();tail,axis=paid(r,THIRD);assert ax==axis==R_AXIS and tail==72
    pairs={}
    for h in LOW:
        _,_,p,(t,a)=fourth(h)
        expect={2:(45680782032831108670831,39,list(range(2,19,2))),4:(5139030800958085467391,38,list(range(2,19,2))),6:(17927599992695293012731085413530644227188758717,18,[1,2,4,5,6,8]),10:(301634411791495202648438156048636327429127357945851619069985634575338185635831514892225209467472889424900319818974765166111223,7,[2])}
        assert (p,t,a)==expect[h]
        pairs[h]=(p,t,a)
    return pairs


def task(job):
    depth,h,k=job
    if depth==3:return price(h,None,'q' if h in DIRECT else MAIN.get(h,'r'),SCAN)
    if depth==4:return price(h,k,FOURTH.get((h,k),'r'),SCAN)
    if job==(5,4,2):
        from H48Q2Bands import verify as assess
        return assess()
    _,_,_,_,(_,a)=descendant(h,depth==6);assert k in a
    r,hs,p,s,_=descendant(h,depth==6)
    return bound({**r,p:k},hs,p,[*s,p,k],DEEP.get(job,'r'),SCAN)


MAIN={j:'wide' for j in (20,22,24,28,30,32)}  # exact four/five-receiver choice, not a search during replay
FOURTH={(10,2):'p'}
DEEP={}
# Only explicitly opened exact owner splits replace their parent leaf.
SPLIT4={(4,2)}
SPLIT5=set()


def inventory():
    pairs=data();work=[];axes=[dict(scope=ROOT,owner=THIRD,initial=R_AXIS,strict_naked_tail=72)]
    for h in R_AXIS:
        if h not in pairs:work.append((3,h,None));continue
        p,t,a=pairs[h];axes.append(dict(scope=[*ROOT,THIRD,h],owner=p,initial=a,strict_naked_tail=t))
        for k in a:
            if (h,k) not in SPLIT4:work.append((4,h,k));continue
            assert k==2
            _,_,q,s,(tail,ax)=descendant(h)
            axes.append(dict(scope=s,owner=q,initial=ax,strict_naked_tail=tail))
            for j in ax:
                if (h,j) not in SPLIT5:work.append((5,h,j));continue
                assert h==j==2
                _,_,u,ss,(tt,aa)=descendant(h,True)
                axes.append(dict(scope=ss,owner=u,initial=aa,strict_naked_tail=tt))
                work.extend((6,h,i) for i in aa)
    return axes,work


def verify(workers):
    assert __debug__ and 1<=workers<=3
    axes,jobs=inventory(); rows=[]
    def accept(job,z):
        depth,h,k=job;s=[*ROOT,THIRD,h]
        if depth==4:s.extend((data()[h][0],k))
        if depth>=5:
            _,_,p,t,_=descendant(h,depth==6);s=[*t,p,k]
        assert z['scope']==s and type(z['closed']) is bool
        rows.append(z)
        print(json.dumps(z,sort_keys=True),flush=True)
    if workers==1:
        for job in jobs:accept(job,task(job))
    else:
        with ProcessPoolExecutor(workers) as pool:
            for job,z in zip(jobs,pool.map(task,jobs),strict=True):accept(job,z)
    assert len(axes)==6 and len(rows)==len(jobs)==51 and len({tuple(z['scope']) for z in rows})==len(rows)
    pending=[z['scope'] for z in rows if not z['closed']]
    return dict(scope=ROOT,closed=not pending,axes=axes,remaining=pending,cases=rows)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');p.add_argument('--workers',type=int,default=1);a=p.parse_args()
    z=verify(a.workers);print(json.dumps(z,sort_keys=True),flush=True)
    if a.check:assert z['closed']
