"""Bounded discovery for the unresolved complement of the Round4 f36 split."""
import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from math import gcd
from pathlib import Path
import re
from subprocess import run, TimeoutExpired
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
R3, R4 = (HERE.parent / f'Round{i}' for i in (3, 4))
sys.path.insert(0, str(R3))
from SevenSearch import B, C, Q, Trial, child_domain, read, store
from SevenEcm import ECM, LIB
from sympy import divisors, isprime

P = 74567947633
ROOT = [(7,24),(Q,36)]
R5 = HERE.parent / 'Round5'
SOURCE = R4 / 'CompulsoryTrialRound4F36.json'
OPEN = (1,2,4,6,8,10,12,14,16,18,20,22,24,26,28,30,32,34,36,38,40,42,44,46,48,50,52,56,58)


def parts(z,e):
    bag = {1:z-1}
    for d in divisors(e+1)[1:]:
        n = z**d-1
        for h,m in bag.items():
            if d % h == 0:
                n //= m
        bag[d] = n
        yield d,n


def ecm(n,a):
    try:
        proc = run(['wsl','-d','Ubuntu','--','timeout',str(a.hard),'env',f'LD_LIBRARY_PATH={LIB}',ECM,'-q','-c',str(a.curves),str(a.b1)],input=f'{n}\n',text=True,capture_output=True,timeout=a.hard+4)
        numbers = {int(v) for v in re.findall(r'\b\d+\b',proc.stdout)}
        return sorted(q for q in numbers if 2<q<n and n%q==0 and isprime(q))
    except TimeoutExpired:
        return []


def profile(rows,trial,forest):
    state = C.State(rows)
    known = set(trial.roots(rows,state))
    known.update(q for q in forest['roots'] if state.D%q==0)
    axes = []
    for q in sorted(known,reverse=True)[:8]:
        ds,tail = child_domain(rows,(19,),q)
        axes.append({'pivot':q,'domain':list(map(int,ds)),'tail':tail})
    return sorted(axes,key=lambda n:(len(n['domain']),-n['pivot']))


def main():
    sys.set_int_max_str_digits(0)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('grow','mandatory','witness','nested','scan'))
    p.add_argument('second',type=int,nargs='+',choices=OPEN)
    p.add_argument('--scratch',type=Path,required=True)
    p.add_argument('--stage',required=True)
    p.add_argument('--prior')
    p.add_argument('--factor-stages',nargs='*',default=[])
    p.add_argument('--pivot',type=int)
    p.add_argument('--count',type=int,default=12)
    p.add_argument('--b1',type=int,default=18000)
    p.add_argument('--curves',type=int,default=48)
    p.add_argument('--hard',type=float,default=4)
    p.add_argument('--seconds',type=float,default=24)
    p.add_argument('--quick',action='store_true')
    a = p.parse_args()
    a.scratch = a.scratch.resolve()
    if a.scratch == HERE.parent or HERE.parent in a.scratch.parents or not all(x.isalnum() for x in [a.stage,*a.factor_stages]+([a.prior] if a.prior else [])) or (a.mode=='nested' and (not a.pivot or len(a.second)!=1)):
        p.error('isolated scratch and alphanumeric stage identifiers required')
    a.scratch.mkdir(parents=True,exist_ok=True)
    source = read(SOURCE); s = source['records']['36']['split']; ds,tail = child_domain(ROOT,(19,),P)
    assert (P,list(map(int,ds)),tail)==(s['pivot'],s['domain'],s['tail'])
    cfg = argparse.Namespace(**source['config']); cfg.preserve=True;cfg.edges=750;cfg.rounds=95
    cfg.witnesses=550;cfg.lookahead=3;cfg.seconds=a.seconds;cfg.limit=0 if a.quick else 11000
    cfg.bits=1600;cfg.witness_bits=2400;cfg.no_bank=False;cfg.resume=False
    cfg.factor_source=sorted(R3.glob('SevenFactors*.json'))+[R3/'SevenSharedFactors.json']+sorted(R4.glob('CompulsoryFactorsRound4*.json'))+sorted(R5.glob('FocusedFactorsRound4*.json'))
    for stage in [*a.factor_stages]+([a.prior] if a.prior else []):
        cfg.factor_source += sorted(a.scratch.glob(f'F36G*{stage}Factors.json'))
    trial = Trial(cfg)
    for g in a.second:
        start=perf_counter(); prefix=f'F36G{g}'; rows=ds[str(g)]; state=C.State(rows)
        old=read(a.scratch/f'{prefix}{a.prior}.json') if a.prior else {}
        prev=old.get('record',s['cases'][str(g)])
        out={'first':36,'second':g,'rows':rows,'stage':a.stage,'prior':a.prior,'prior_floor':prev['best_floor'],
             'parameters':{**vars(a),'scratch':str(a.scratch)},'books':[v.name for v in cfg.factor_source]}
        path=a.scratch/f'{prefix}{a.stage}.json'; factorpath=a.scratch/f'{prefix}{a.stage}Factors.json'
        if a.mode=='scan':
            out['axes']=profile(rows,trial,prev['forest']); store(path,out)
            print(g,[(x['pivot'],len(x['domain']),x['tail']) for x in out['axes']],flush=True)
            continue
        if a.mode in ('grow','nested'):
            if a.mode=='grow':
                rec=trial.search(rows,prev['forest']);out['record']=rec
                print(g,rec['best_floor'],rec['strict_hint'],rec['seconds'],flush=True)
            else:
                q=a.pivot
                assert q not in state.rows and q not in state.bad and state.D%q==0 and isprime(q)
                sub,t=child_domain(rows,(19,),q)
                out.update(pivot=q,tail=t,domain=list(map(int,sub)),cases={})
                for h,child in sub.items():
                    stable=old.get('cases',{}).get(h) if old.get('pivot')==q else None
                    rec=stable if stable and stable['strict_hint'] else trial.search(child,(stable or prev)['forest'])
                    out['cases'][h]=rec;store(path,out)
                    print(g,h,rec['best_floor'],rec['strict_hint'],rec['seconds'],flush=True)
            store(path,out);store(factorpath,trial.factbook)
            continue
        if a.mode=='mandatory':
            work=[(P,g,state.D)]
        else:
            f=prev['forest'];ff=C.Forest(state,f['roots'],f['owners'],f['head'],record=True)
            _,mark=ff.lower()
            work=sorted(set(ff.witness(mark)),key=lambda v:(-v[2].bit_length(),v[0]))
        facets=[]; hints={}; records=[]
        for z,e,c in work:
            for d,n in parts(z,e):
                r=gcd(c,n)
                if a.mode=='mandatory':
                    for q in trial.factors(z,e):
                        if q>1:
                            while r%q==0:
                                r//=q
                if r<=1: continue
                if isprime(r):
                    hints.setdefault(f'{z},{e}',set()).add(r)
                    records.append([z,e,d,r.bit_length(),[r]])
                elif len(facets)<a.count:
                    facets.append((z,e,d,r))
            if len(facets)>=a.count: break
        with ThreadPoolExecutor(max_workers=3) as pool:
            for (z,e,d,r), qs in zip(facets,pool.map(lambda item: ecm(item[3],a),facets)):
                qs=set(qs)
                if qs:
                    residue=r
                    for q in qs:
                        while residue%q==0: residue//=q
                    if residue>1 and isprime(residue): qs.add(residue)
                    hints.setdefault(f'{z},{e}',set()).update(qs)
                records.append([z,e,d,r.bit_length(),sorted(qs)])
        out['ecm_components']=records;store(path,out);store(factorpath,{k:sorted(qs) for k,qs in hints.items()})
        print(g,a.mode,len(records),sum(map(len,hints.values())),round(perf_counter()-start,4),flush=True)


if __name__=='__main__':
    main()
