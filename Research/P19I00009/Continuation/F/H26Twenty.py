"""h26 P20 condition exact abundance and price roles separately."""
import sys,json
from pathlib import Path
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H26Banks import setup,bans,R,P,T,S,E,V,seed,bank,cost,accepts
import Carrier as C


def run(check=False,carriers=False):
    assert __debug__
    a,h=setup();assert 20 in a['primary']['spectrum']
    rows={**seed(26),P:20};X,o,D=E.state(rows);w=bans(rows,h);ban=w['bans'];ns=w['names'];ts=(T,S,P)
    assert ban==(5,11,13,17,23,29,31)
    f,c,s=bank.fermat,bank.cost,bank.ratio
    def ratio(p,k,tt,gg,rr,out):
        z=R.C.sigma(p,k)
        if p in ban or any(z%u==0 for u in ban):return None
        return s(p,k,tt,gg,rr,out)
    bank.fermat=lambda p:p not in ban and accepts(p);bank.cost=cost;bank.ratio=ratio
    try:
        d=C.output(rows,ts,ns)
    finally:
        bank.fermat,bank.cost,bank.ratio=f,c,s
    env,pairs,free,scans,cuts=C.project(d)
    report=dict(scope=[12,26,P,20],bans=ban,strict_named_nonlinear=True,interior=len(d['interior']),named=len(d['named_open']),
                free=len(free),env=list(map(len,env)),indices=[i for _,i,_ in d['blocks']],pairs=pairs,closed=False)
    zs=[]
    if carriers or check:
        for j,e in enumerate(env):
            if not e:continue
            z=C.carrier(d,j,e,budget=350000,early=False);z['remaining']=len(z['remaining']);zs.append(z)
        report['carriers']=zs
        report['closed']=not any((d['interior'],d['named_open'],free)) and all(c['complete'] and not c['open'] for c in zs)
    if check:
        assert report['closed'] and report['indices']==[13,27,7,21] and report['env']==[3365,0,0,0]
        assert len(zs)==1 and zs[0]['d']==13 and zs[0]['stats']['crt']==672
    return report

if __name__=='__main__':
    assert sys.argv[1:] in ([],['--check'],['--carriers'])
    print(json.dumps(run(sys.argv[1:]==['--check'],sys.argv[1:]==['--carriers'])),flush=True)
