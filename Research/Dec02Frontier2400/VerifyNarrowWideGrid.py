"""Recompute full formerly long windows at the certified 10^582 cutoff."""
import argparse,json,sys
from subprocess import run
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from functools import partial
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from VerifyWideGrid import replay,blocked,P,S,MIN


def check(ij,binary):
    i,j=ij;m=P**i*S**j; maximum=10**582//(2*m)
    assert maximum>=1
    if binary is None:
        return replay(ij,582,False)
    so=run([binary,str(m),str(maximum)],check=True,capture_output=True,text=True,timeout=2400).stdout.splitlines()
    assert so[-1].split()==['COMPLETE',str(maximum)]
    ks=list(map(int,so[:-1]));assert ks==sorted(set(ks)) and all(1<=k<=maximum and k%2 for k in ks)
    for k in ks:
        if not blocked(2*m*k-1):raise ValueError('unresolved coordinate',ij,k)
    return dict(ij=list(ij),kmax=maximum,status='excluded',fermat_survivors=len(ks))


def main():
    if not __debug__:raise SystemExit('Assertions required')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--scanner',type=Path);p.add_argument('--workers',type=int,default=4);p.add_argument('--record',type=Path);p.add_argument('--band',choices=('second','third'),default='second');a=p.parse_args()
    before=10**583-1
    lower,upper=(350000,2500000) if a.band=='second' else (2500000,10000000)
    band=[(i,j) for i in range(1,269) for j in range(1,102) if (m:=P**i*S**j) and MIN<=2*m-1 and (4*lower+2)*m-1<=before<(4*upper+2)*m-1]
    first=json.loads((H/'Wider583Coverage.json').read_bytes());old={tuple(r['ij']) for r in first['rows']}
    assert len(band)==(30 if a.band=='second' else 21) and not set(band)&old
    if a.band=='third':
        verified=json.loads((H/'NarrowWideGrid31.json').read_bytes())
        assert len(verified['rows'])==30 and not set(band)&{tuple(r['ij']) for r in verified['rows']}
    assert all((4*4001+2)*P**i*S**j-1<=10**582-1 for i,j in band)
    binary=str(a.scanner.resolve(strict=True)) if a.scanner else None
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        rows=[]
        for d in ex.map(partial(check,binary=binary),band):
            assert d['status']=='excluded'; rows.append(d);print(d,flush=True)
    res=dict(rows=rows,exponent=582,band_defined_at_exponent=583,retained_positive=(23981 if a.band=='second' else 23951)-len(rows))
    if a.record:
        with a.record.open('x',encoding='utf8') as f:json.dump(res,f,indent=2,sort_keys=True);f.write('\n')
    else:
        name='NarrowWideGrid31.json' if a.band=='second' else 'NarrowWideGrid31Third.json'
        assert res==json.loads((H/name).read_bytes())
    print('PASS all',len(rows),'disjoint entire coordinates against 10^582; open',res['retained_positive'],flush=True)

if __name__=='__main__':main()
