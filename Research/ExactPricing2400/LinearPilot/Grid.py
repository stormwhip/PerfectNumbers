"""Matched 4001 short-window grid delta after the new exterior cutoff."""
import argparse,json
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from hashlib import sha256
from pathlib import Path
import sys
from time import perf_counter

H=Path(__file__).resolve().parent
R=H.parents[1]
D=R/'Dec02Frontier2400'
sys.path[:0]=[str(D),str(R/'DualKeyBreakthrough2400'/'Theory')]
from VerifyScaledGrid import replay,MIN,P,S

BASE=4001
WIDE=['Wider583Coverage.json','NarrowWideGrid31.json']+[
    'NarrowWideGrid31'+t+'.json' for t in ('Third','Fourth','Fifth','Sixth','Seventh','Eighth')]


def need(x,m):
    if not x:raise ValueError(m)


def old_wide():
    B=set(); pins={}
    for file in WIDE:
        raw=(D/file).read_bytes().replace(b'\r\n',b'\n')
        pins[file]=sha256(raw).hexdigest()
        z=json.loads(raw)
        c={tuple(r['ij']) for r in z['rows'] if r['status']=='excluded' and all(r['ij'])}
        need(not B&c,'wide historic overlap')
        B |= c
    need(len(B)==166 and z['retained_positive']==23881,'wide union scope')
    return B,pins


def matched(factor,exponent,workers):
    W,pins=old_wide()
    old=13*10**580-1
    new=factor*10**exponent-1
    need(0<new<old and MIN<old,'threshold order')
    # This is a matched historical domain: MIN remains the old lower
    # coordinate endpoint. If the new strict cap is below MIN, all selected
    # windows are empty, independently of the emitter-order test.
    todo=[]; inherited=0; shift=0
    for i in range(1,269):
        for j in range(1,102):
            m=P**i*S**j;lo=2*m-1
            if (i,j) in W:
                inherited+=1;continue
            if lo<MIN or lo>old:continue
            if (old+1)//(2*m)==(new+1)//(2*m):continue
            if lo+BASE*4*m>new:
                todo.append((i,j))
                shift+=lo+BASE*4*m<=old
    print('eligible changed short windows',len(todo),'newly short',shift,'prior wide',inherited,flush=True)
    with ProcessPoolExecutor(max_workers=workers) as ex:
        ac=list(ex.map(partial(replay,Q=new),todo))
    b=[tuple(row['ij']) for row in ac if row['excluded']]
    shared=[]; new_closed=[]
    # For previously long windows we compare to the actual historical proof
    # predicate (short cap or explicit wide list), not a censored new search
    # with millions of k. They enter this ablation exactly once.
    oldshort=[(i,j) for i,j in b if (4*BASE+2)*P**i*S**j-1>old]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        oldresult={tuple(row['ij']):row for row in ex.map(partial(replay,Q=old),oldshort)}
    for ij in b:
        if ij in oldresult and oldresult[ij]['excluded']:shared.append(ij)
        else:new_closed.append(ij)
    print('new closures',len(new_closed),'already short-closed',len(shared),'remaining',23881-len(new_closed),flush=True)
    return dict(old=f'13*10^580',new=f'{factor}*10^{exponent}',matched_limit=BASE,
                inherited_open=23881,pins=pins,delta=len(new_closed),open=23881-len(new_closed),
                comparisons=ac,old_short=list(oldresult.values()),closed=new_closed)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workers',type=int,default=4)
    p.add_argument('--factor',type=int,default=1)
    p.add_argument('--exponent',type=int,default=580)
    p.add_argument('--out',type=Path)
    p.add_argument('--compare',type=Path)
    a=p.parse_args(); t=perf_counter()
    res=matched(a.factor,a.exponent,a.workers)
    if a.out:a.out.write_text(json.dumps(res,indent=1)+'\n',encoding='ascii')
    if a.compare:need(json.loads(json.dumps(res))==json.loads(a.compare.read_bytes()),'grid receipt mismatch')
    print('PASS matched grid',perf_counter()-t)
