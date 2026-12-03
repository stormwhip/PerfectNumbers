"""Post-fifth exterior-only bootstrap. Does not change the frozen ordinary K150 chain."""
import sys,argparse,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from NetBudget import run
from Grid7 import project
from ExteriorFloor import floor
from FixedEuler import P,S
from SourceCell import failure

def make_report(k,power,verify=True):
    from Band import baseline,Q
    from Replay import BANDS
    from Coverage import compact
    m,base=baseline();axes={(i,0)for i in range(269)}|{(0,j)for j in range(102)}
    scalar=set(project(k,'five'));high=set()
    for hi in BANDS:
        data=json.loads((HERE/f'Band{hi}.json').read_bytes());high.update(tuple(r['ij']) for r in data['rows'])
    assert not scalar&high and high<=base
    positive=base-scalar-high;remaining=positive|(axes-scalar)
    rs=floor(power,k,'five')
    if verify:
        for q,i,j,s in rs:
            issue=failure(q,P**i*S**j,'five');assert not issue,(q,i,j,s,issue)
    from FixedEuler import candidates,root,X,D,Y,B
    rows=[]
    for i,j in sorted({(i,j) for q,i,j,s in rs}):
        try:qq=list(candidates(i,j,k,'five',150001))
        except ArithmeticError:continue
        if not any(q>10**power for s,q,c in qq):rows.append([i,j])
    extra=set(map(tuple,rows));assert extra<=remaining
    remaining-=extra;positive-=extra
    leastM=root((X**40*D**8*Y**78*10**(40*k)*(10**power+1)**40-1)//(B**40*2**474),78)+1
    return dict(K=k,whole_low=len(scalar|extra),positive_low=len((scalar|extra)&base),floor_reinjection=rows,M_inclusive=str(leastM),source_debit=dict(internal=150,large=85,small=75),predecessor_K=150,predecessor_floor=139,reserve='1/5',upper=str(Q),lower_exclusive=str(10**power),base=len(base),scalar_whole=len(scalar),scalar_positive=len(scalar&base),high_positive=len(high),after_positive=len(positive),remaining_axes=compact(remaining&axes),remaining_positive=compact(positive),closed_actuals=[[i,j,s]for q,i,j,s in rs],coordinate_q_minimum=str(min(2*P**i*S**j-1 for i,j in remaining)))

def replay(k,power,qpower=139,scan=500000,compare=None):
    # Caller first replays whole K150 chain, Internal140, FullReserve5, both
    # omitted-supplier bounds, and ExteriorFloor 139 fifth. K155 never goes
    # into an old internal packet or the K150 proof to establish that q floor.
    assert __debug__ and k>150 and qpower==139
    print('PASS exterior-only premium',run(k,qmin=10**qpower+1,prior=150,exterior=True,scan=scan),flush=True)
    d=make_report(k,power);print('PASS fifth scalar',k,d['scalar_whole'],d['scalar_positive'],'remaining',d['after_positive'],flush=True)
    if compare and json.loads(compare.read_bytes())!=d:raise ValueError('post-fifth complete residual mismatch')
    print('PASS source floor',power,k,len(d['closed_actuals']),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('K',type=int,default=155,nargs='?');p.add_argument('--power',type=int,default=144);p.add_argument('--scan',type=int,default=500000);p.add_argument('--compare',type=Path);a=p.parse_args();replay(a.K,a.power,scan=a.scan,compare=a.compare)
