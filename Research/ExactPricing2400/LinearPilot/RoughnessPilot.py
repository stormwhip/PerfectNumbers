"""Provisional exact both-block roughness refinement for faster lower cutoffs."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import argparse,json
from functools import partial
from concurrent.futures import ProcessPoolExecutor
from Cofactor import F,H,need,work,windows
from OddCompletion import compiled_scan,refined,with_analytic_17
from SmallBudget import verify,prime
from SpeedJoin import exact_work


def worker(row,R,binary,analytic,K,Q):
    F.R=R
    if binary is None:
        task=work
    else:task=partial(exact_work,binary=binary)
    if analytic:return with_analytic_17(row,K,Q,task)
    return task(row)


def main():
    need(__debug__,'replay necessarily uses assertions in frozen inputs')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rough',type=int,default=10**12)
    p.add_argument('--factor',type=int,default=5)
    p.add_argument('--exponent',type=int,default=573)
    p.add_argument('--workers',type=int,default=2)
    p.add_argument('--join',type=Path,required=True)
    p.add_argument('--scanner',type=Path,required=True)
    p.add_argument('--analytic-17',action='store_true')
    p.add_argument('--only-A',action='store_true',help='use original roughness on C; require its entire source census empty')
    p.add_argument('--out',type=Path)
    p.add_argument('--compare',type=Path)
    a=p.parse_args();K=10**75;Q=a.factor*10**a.exponent
    R0=F.R
    need(R0<=a.rough<=10**14,'refined roughness scope')
    scan=partial(compiled_scan,binary=a.scanner.resolve(strict=True))
    blocks=[(269,F.A)] if a.only_A else [(269,F.A),(103,F.C)]
    # C stays at R0 in the proof. The original F.R census already excludes
    # every C source with the stronger K (but deliberately not stronger R).
    c_original={key:u for key,u in windows(K,Q).items() if key[0]==103}
    if a.only_A:need(not c_original,'nonempty C census needs its original-window proof')
    need(all(l<R0 and prime(l) and z%l for l,z in blocks),'order exclusions for exceptional primes')
    counts=[scan(z,l,R0,a.rough-1) for l,z in blocks]
    print('roughness floor',a.rough,'verified divisibility trials',counts,flush=True)
    extra={(r,h):v for r,h,v in json.loads((H/'SmallFactors.json').read_bytes())}
    # The abundance proof still pays the original conservative block roughness.
    # Stronger roughness enters only the subsequent disjoint cofactor accounting.
    mass=verify(K,extras=extra,eu_min=Q)
    F.R=a.rough
    windows.cache_clear()
    ell_only=269 if a.only_A else None
    # In the uniform census each A size bound spends K_model*R_A for
    # the opposite C block's parity lift. In A-only mode C still has R0.
    K_model=K*R0//a.rough if a.only_A else K
    need(K_model>0 and K_model*a.rough<=K*(R0 if a.only_A else a.rough),'opposite block compensation')
    wins,traces=refined(K_model,Q,scan,ell_only)
    if a.only_A:wins |= c_original
    print('refined exact windows',len(wins),flush=True)
    task=partial(worker,R=a.rough,binary=a.join.resolve(strict=True),analytic=a.analytic_17,K=K_model,Q=Q)
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        tests=list(ex.map(task,sorted(wins.items())))
    per_block={ell:(a.rough if not a.only_A or ell==269 else R0) for ell in (269,103)}
    need(all(r['lower']>=per_block[r['key'][0]] or r['lower']>r['upper'] for r in tests if 'lower' in r),'emitter/cofactor lower range below block floor')
    if a.only_A:need(all(r['key'][0]==269 for r in tests),'non-A row in tightened census')
    report=dict(Q=str(Q),K=str(K),R=a.rough,base_roughness=R0,rough_trial_counts=counts,mass=mass,
                standard_windows=len([k for k in windows(K_model,Q) if ell_only is None or k[0]==ell_only]),
                refined_windows=len(wins),traces=traces,tests=tests)
    if a.only_A:report['K_A']=str(K_model)
    need(all(r['result']['excluded'] for r in tests),'unresolved cutoff window')
    if a.compare: need(json.loads(json.dumps(report))==json.loads(a.compare.read_bytes()),'roughness replay receipt difference')
    if a.out: a.out.write_text(json.dumps(report,indent=1)+'\n',encoding='ascii')
    print('COMPLETE',len(tests),flush=True)

if __name__=='__main__':main()
