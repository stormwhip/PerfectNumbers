"""Recompute full formerly long windows at the certified 10^582 cutoff."""
import argparse,json,sys
from subprocess import run
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from functools import partial
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from VerifyWideGrid import blocked,P,S,MIN
from math import gcd


def check(ij,binary,Q):
    i,j=ij;m=P**i*S**j; maximum=Q//(2*m)
    assert maximum>=1
    if binary is None:
        from OrderSlit import small
        ks=[]
        for k in range(1,maximum+1,2):
            if gcd(k,7*11*19*P*S)!=1:continue
            n=2*m*k-1
            if any(n%t==0 for t in small) or pow(2,n-1,n)!=1:continue
            ks.append(k)
        for k in ks:
            if not blocked(2*m*k-1):raise ValueError('unresolved coordinate',ij,k)
        return dict(ij=list(ij),kmax=maximum,status='excluded',fermat_survivors=len(ks))
    so=run([binary,str(m),str(maximum)],check=True,capture_output=True,text=True,timeout=2400).stdout.splitlines()
    assert so[-1].split()==['COMPLETE',str(maximum)]
    ks=list(map(int,so[:-1]));assert ks==sorted(set(ks)) and all(1<=k<=maximum and k%2 for k in ks)
    for k in ks:
        if not blocked(2*m*k-1):raise ValueError('unresolved coordinate',ij,k)
    return dict(ij=list(ij),kmax=maximum,status='excluded',fermat_survivors=len(ks))


def main():
    if not __debug__:raise SystemExit('Assertions required')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--scanner',type=Path);p.add_argument('--workers',type=int,default=4);p.add_argument('--record',type=Path)
    specs={'second':(350000,2500000,30,23981,10**582,'NarrowWideGrid31.json'),
           'third':(2500000,10000000,21,23951,10**582,'NarrowWideGrid31Third.json'),
           'fourth':(10000000,20000000,10,23930,5*10**581,'NarrowWideGrid31Fourth.json'),
           'fifth':(20000000,40000000,9,23920,5*10**581,'NarrowWideGrid31Fifth.json'),
           'sixth':(40000000,100000000,15,23911,2*10**581,'NarrowWideGrid31Sixth.json'),
           'seventh':(100000000,200000000,9,23896,2*10**581,'NarrowWideGrid31Seventh.json'),
           'eighth':(200000000,300000000,6,23887,13*10**580,'NarrowWideGrid31Eighth.json')}
    p.add_argument('--band',choices=specs,default='second');a=p.parse_args()
    before=10**583-1;lower,upper,count,initial,Q,name=specs[a.band]
    band=[(i,j) for i in range(1,269) for j in range(1,102) if (m:=P**i*S**j) and MIN<=2*m-1 and (4*lower+2)*m-1<=before<(4*upper+2)*m-1]
    first=json.loads((H/'Wider583Coverage.json').read_bytes());old={tuple(r['ij']) for r in first['rows']}
    for key,(_,_,n,_,_,prior) in specs.items():
        if key==a.band:break
        rows=json.loads((H/prior).read_bytes())['rows'];coords={tuple(r['ij']) for r in rows}
        assert len(coords)==n and not old&coords
        old.update(coords)
    assert len(band)==count and not set(band)&old
    assert all((4*4001+2)*P**i*S**j-1<=Q-1 for i,j in band)
    binary=str(a.scanner.resolve(strict=True)) if a.scanner else None
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        rows=[]
        for d in ex.map(partial(check,binary=binary,Q=Q),band):
            assert d['status']=='excluded'; rows.append(d);print(d,flush=True)
    res=dict(rows=rows,exponent=582,band_defined_at_exponent=583,retained_positive=initial-len(rows))
    if Q==13*10**580:res.update(exponent=580,factor=13)
    elif Q!=10**582:res.update(exponent=581,factor=Q//10**581)
    if a.record:
        with a.record.open('x',encoding='utf8') as f:json.dump(res,f,indent=2,sort_keys=True);f.write('\n')
    else:
        assert res==json.loads((H/name).read_bytes())
    print('PASS all',len(rows),'disjoint entire coordinates; open',res['retained_positive'],flush=True)

if __name__=='__main__':main()
