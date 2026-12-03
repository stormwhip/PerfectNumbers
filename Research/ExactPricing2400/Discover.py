"""Reproduce exact experiment and finite multiplier discovery; not trusted.

python -B Research/ExactPricing2400/Discover.py [--quick] [--scan]
`--quick` omits diagnostic positive-price/contribution rows, `--scan` seeks a
higher f4 capacity price on a small prespecified lattice. Default writes the
published comparison with decimal powers represented as integer numerators.
"""
import argparse
import json
from time import perf_counter

from Verify import FIBERS, H, Q, Dual, load, report


def witness(theta=Q, flow=(0,0,0), alpha=0, beta=(0,0,0), **opts):
    return {'theta':theta,'flow':list(flow),'alpha':alpha,'beta':list(beta),**opts}


def evaluation(s,w):
    return Dual(s,w['theta'],w['flow'],w['alpha'],w['beta'],w.get('parity',False),
                w.get('implicit',False),w.get('characters',False)).lower()


def benchmark(f, quick, scan):
    targets = (13,5229043,3,23,41,181,313,499,859) if f==4 else (13,5229043,3)
    def flow(a,b,c,extra=0):
        return (a,b,c)+(extra,)*(len(targets)-3)
    def priced(**opts):
        opts.setdefault('flow',flow(0,0,0))
        return witness(**opts)
    s,b = load(f,targets,3)
    opts = {'parity':True,'characters':True}
    cases = {
        'forest-only':priced(),
        'parity':priced(parity=True),
        'characters':priced(**opts),
    }
    if f==4:
        lam = -71761
        cases['capacity-3'] = witness(flow=flow(0,0,lam))
        cases['capacity-3-parity'] = witness(flow=flow(0,0,lam),parity=True)
        cases['capacity-3-characters'] = witness(flow=flow(0,0,lam),**opts)
        cases['capacity-7-characters'] = witness(flow=flow(0,0,lam,-Q),**opts)
        if scan:
            start = perf_counter()
            best = (None,0)
            for lam in range(-72025,-71199,64):
                w = witness(flow=flow(0,0,lam,-Q),**opts)
                v = evaluation(s,w)
                if v is not None and (best[0] is None or v>best[0]):
                    best = v,lam
            print('scan',best,'time',perf_counter()-start,flush=True)
    if not quick:
        # Same-split diagnostics: no comparison to a weaker abundance-only
        # state. Chosen price set need not beat the no-split full forest.
        split = Q-512
        if f==4:
            cases['split-control'] = priced(theta=split,**opts)
            cases['split-multiplicity'] = priced(theta=split,beta=(64,0,0),**opts)
            cases['split-abundance'] = priced(theta=split,alpha=128,**opts)
        if f==130:
            cases['split-control'] = witness(theta=split,**opts)
            cases['split-multitarget-coarse'] = witness(theta=split,flow=(1024,256,0),**opts)
            cases['split-multitarget-Hensel'] = witness(theta=split,flow=(1024,256,0),implicit=True,**opts)
    results = {}
    for label,w in cases.items():
        start = perf_counter()
        v = evaluation(s,w)
        if v is not None:
            results[label] = w|{'value':v}
            print(f,f'{label:<28}',report(v,b),f'{perf_counter()-start:.3f}s',flush=True)
        else:
            print(f,label,'REJECTED exterior budget',flush=True)
    s.options.cache_clear()
    s.tail_info.cache_clear()
    return {'f':f,'small':3,'targets':targets,'cases':results}


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--quick',action='store_true')
    parser.add_argument('--scan',action='store_true')
    args = parser.parse_args()
    data = {'states':[benchmark(f,args.quick,args.scan) for f in FIBERS]}
    output = H/('PricesQuick.json' if args.quick else 'Prices.json')
    temp = output.with_suffix('.tmp')
    temp.write_text(json.dumps(data,indent=2)+'\n',encoding='utf8')
    temp.replace(output)
