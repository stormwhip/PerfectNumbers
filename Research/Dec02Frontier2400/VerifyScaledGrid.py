"""Read-only whole-grid delta at a rational threshold, inheriting existing exclusions."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from math import gcd
from functools import partial
import argparse,json,sys,time
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from VerifyThirtyOne import v

sys.path.insert(0,str(v.FROZEN_TH))
from OrderSlit import blocked,small,MIN,P,S


def replay(pair,Q):
    i,j=pair; m=P**i*S**j; n=(Q+1)//(2*m); fermat=0
    for k in range(1,n+1,2):
        if gcd(k,7*11*19*P*S)>1: continue
        q=2*m*k-1
        if any(q%p==0 for p in small) or pow(2,q-1,q)!=1: continue
        fermat+=1
        if not blocked(q):return dict(ij=pair,kmax=n,fermat=fermat,excluded=False)
    return dict(ij=pair,kmax=n,fermat=fermat,excluded=True)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('out',type=Path);p.add_argument('--workers',type=int,default=3);p.add_argument('--factor',type=int,choices=(1,2,3,4,5,8),default=8);a=p.parse_args()
    if not __debug__: raise SystemExit('Assertions required')
    inherited=json.loads(a.source.read_bytes()); older=10**583-1; Q=a.factor*10**582-1; base=4001
    assert inherited['exponent']==583 and inherited['old_limit']==4001 and inherited['k_half_limit']==350000
    next_mass=[]; narrow=[]; reclaimed=[]; inherited_positive={tuple(r['ij']) for r in inherited['rows'] if r['status']=='excluded' and all(r['ij'])}
    for i in range(1,269):
        for j in range(1,102):
            m=P**i*S**j; lo=2*m-1
            if Q<lo<=older: next_mass.append((i,j))
            if MIN<=lo<=Q and lo+base*4*m>Q and lo+base*4*m<=older:
                narrow.append((i,j))
            if MIN<=lo<=Q and lo+base*4*m>Q and lo+base*4*m>older:
                reclaimed.append((i,j))
    # Old short windows could already be closed; repeat both thresholds only on
    # candidates with changed integer k cap (unchanged candidates cost nothing).
    reclaim=[(i,j) for i,j in reclaimed if (older+1)//(2*P**i*S**j)!=(Q+1)//(2*P**i*S**j)]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        was={tuple(r['ij']):r['excluded'] for r in pool.map(partial(replay,Q=older),next_mass+reclaim)}
        now={tuple(r['ij']):r['excluded'] for r in pool.map(partial(replay,Q=Q),reclaim+narrow)}
    newly=set(p for p in next_mass if not was[p]) | set(p for p in reclaim if not was[p] and now[p]) | set(p for p in narrow if now[p])
    assert not (set(next_mass)&inherited_positive)
    out=dict(base=4001,new_cutoff=f'{a.factor}*10^582',mass_change=sum(not was[p] for p in next_mass),shortened=sum(not was[p] and now[p] for p in reclaim),
             window_shift=sum(now[p] for p in narrow),overlap=len(newly&inherited_positive),delta=len(newly-inherited_positive),
             newly=sorted(newly),open_positive_after=23981-len(newly-inherited_positive))
    a.out.write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(out,flush=True)


if __name__=='__main__':main()
