"""Autonomous bounded discovery, packing and cold replay from a trusted cold frontier.

No manual trial forests, donor books, optional factor bank, or fixed leaf schedule.
The caller is responsible for obtaining the input from independent cold replay.
"""
import argparse
from collections import defaultdict
from functools import cache
from hashlib import sha256
from heapq import heappop, heappush
import json
from math import gcd
from pathlib import Path
from subprocess import CalledProcessError, run, TimeoutExpired
import sys
from time import perf_counter

HERE=Path(__file__).resolve().parent
R3=HERE.parent/'Round3'
sys.path.insert(0,str(R3))
from SevenSearch import B,C,Q,Trial,child_domain,domain,read,store
from SevenEcm import ECM,LIB
from AutoAbsence import derive_absences
from sympy import divisors,isprime,primerange

MAX_DEPTH=5


class CleanTrial(Trial):
    """Inherited arithmetic and witness growth, explicitly empty discovery books."""
    def __init__(self, args):
        self.a=args
        self.labels=set(primerange(3,30000))
        self.ordered=sorted(self.labels)
        self.adj=defaultdict(set)
        self.book={}
        self.factbook={}


def parse_frontier(report):
    if report.get('key')!=[7,24] or report.get('bound_exponent')!=2400 or report.get('forbidden')!=[19]:
        raise ValueError('argument is not a canonical (7,24) frontier')
    remaining=report['remaining']
    if len(set(remaining))!=len(remaining) or any(type(f) is not int or f not in domain()[0] for f in remaining):
        raise ValueError('invalid remaining first domain')
    nodes=[]
    for f in sorted(remaining):
        data=report['fibres'].get(str(f))
        paths=data['open_paths'] if data is not None else [[]]
        if not paths or (data is not None and data['whole_first']):
            raise ValueError('frontier marks a remaining first complete')
        canonical=set()
        for p in paths:
            rows=[(7,24),(Q,f)]; path=[]
            for q,e in p:
                st=C.State(rows)
                if type(q) is not int or type(e) is not int or q in st.rows or q in st.bad or st.D%q or not isprime(q):
                    raise ValueError('not an exact forced prefix')
                ds,_=exact_children(tuple(rows),q)
                if str(e) not in ds:
                    raise ValueError('incompatible height in frontier')
                rows=ds[str(e)]; path.append((q,e))
            t=tuple(path)
            if t in canonical or len(t)>MAX_DEPTH:
                raise ValueError('duplicate or too deep frontier path')
            canonical.add(t)
            nodes.append((f,t,rows,len(paths)))
        if any(t[:k] in canonical for t in canonical for k in range(len(t))):
            raise ValueError('frontier paths are not an antichain')
    return nodes


@cache
def exact_children(rows,q):
    return child_domain(list(rows),(19,),q)


def residuals(rows,trial,forest):
    """Rank mandatory residuals ahead of actual minimizing-witness residuals."""
    st=C.State(rows)
    raw=[(z,e,st.D,True) for z,e in rows]
    if forest:
        ff=C.Forest(st,forest['roots'],forest['owners'],forest['head'],record=True)
        _,mark=ff.lower()
        raw.extend((z,e,c,False) for z,e,c in ff.witness(mark) if c>1)
    seen=set(); work=[]
    for z,e,c,mandatory in raw:
        if (z,e) in seen:
            continue
        seen.add((z,e)); pieces={1:z-1}
        for d in divisors(e+1)[1:]:
            n=z**d-1
            for h,v in pieces.items():
                if d%h==0:
                    n//=v
            pieces[d]=n
            n=gcd(n,c)
            for p in trial.factbook.get(f'{z},{e}',()):
                while n%p==0:
                    n//=p
            if n>1 and not isprime(n):
                work.append((not mandatory,n.bit_length(),z,e,d,n))
    # Favor affordable exact mandatory components, then the largest unresolved
    # witness components still within the same screened bit ceiling.
    return sorted((x for x in work if x[1]<=1800),key=lambda x:(x[0],x[1] if not x[0] else -x[1],x[2:5]))


def factor(rows,trial,forest,a,deadline):
    log=[]
    for _,bits,z,e,d,n in residuals(rows,trial,forest):
        left=deadline-perf_counter()
        limit=min(a.ecm_seconds,left)
        if len(log)>=a.ecm_components or limit<0.1:
            break
        b1=12000 if bits<=520 else 22000
        try:
            cp=run(['wsl','-d','Ubuntu','--','timeout',str(limit),'env',f'LD_LIBRARY_PATH={LIB}',ECM,'-q','-c','48',str(b1)],input=f'{n}\n',text=True,capture_output=True,timeout=limit+2)
            hints={int(t) for t in cp.stdout.split() if t.isdecimal()}
            keep={p for p in hints if 2<p<n and n%p==0 and isprime(p)}
        except (TimeoutExpired,OSError):
            keep=set()
        k=f'{z},{e}'
        if keep:
            trial.factbook[k]=sorted(set(trial.factbook.get(k,())) | keep)
        log.append({'owner':z,'height':e,'component':d,'bits':bits,'B1':b1,'prime_hints':sorted(keep)})
    # Trial.factors caches old outputs; refresh them after introducing new facts.
    if any(x['prime_hints'] for x in log):
        trial.factors.cache_clear()
    return log


def screen(rows,trial,forest,a,deadline):
    st=C.State(rows); ranks=[]
    for q in sorted(set(forest['roots']) | set(trial.roots(rows,st)),reverse=True)[:a.axes]:
        if perf_counter()>=deadline:
            break
        ds,tail=exact_children(tuple(rows),q)
        if len(ds)<=a.width:
            # Estimate by exact one-forest check using only eligible preserved
            # labels. Rank on residual child count and worst surviving bound.
            floors={}; children={}; complete=True
            for h,rr in ds.items():
                if perf_counter()>=deadline:
                    complete=False;break
                v=C.State(rr)
                rt,ed=trial.seed(rr,v,forest,True)
                value=C.Forest(v,rt,ed,trial.a.head).lower()[0]
                floors[h]=(value>B,len(str(value))-1)
                if value>B:
                    children[h]={'roots':rt,'owners':ed,'head':trial.a.head}
            if complete:
                live=[floor for ok,floor in floors.values() if not ok]
                ranks.append(((len(live),-min(live,default=10**6),len(ds),q.bit_length(),q),q,ds,tail,floors,children))
    return sorted(ranks,key=lambda x:x[0])


def wrap(path,tree):
    for q,e in reversed(path):
        tree={'pivot':q,'cases':{str(e):tree}}
    return tree


def masked_try(rows,forest):
    """An exact local absence may strengthen the direct leaf without refining its axis."""
    extra=sorted(derive_absences(rows))
    if not extra:
        return None, None
    state=C.State(rows,absent=tuple(extra))
    if state.conflict:
        return None, {'absent':extra,'conflict':True}
    blocked=set(state.bad)
    roots=[q for q in forest['roots'] if q not in blocked]
    edges=[]; live=set(roots)
    for q,z in forest['owners']:
        if q not in blocked and z in live:
            edges.append([q,z]); live.add(q)
    masked={'roots':roots,'owners':edges,'head':forest['head']}
    value=C.Forest(state,roots,edges,forest['head']).lower()[0]
    return ({'forest':masked,'absent':extra} if value>B else None), {'absent':extra,'floor':len(str(value))-1}


def subjects(node):
    if 'forest' in node:
        yield from subjects(node['forest'])
    elif 'pivot' in node:
        q=node['pivot']
        if q>=2**64:
            yield q
        for child in node['cases'].values():
            yield from subjects(child)
    else:
        yield from (q for q in node['roots'] if q>=2**64)
        yield from (q for q,_ in node['owners'] if q>=2**64)


def pack(f,tree,out,seq,gp,book,timeout):
    want=set(subjects(tree)); missing=sorted(want-book.keys())
    for i in range(0,len(missing),16):
        batch=missing[i:i+16]
        p=run(['wsl','-d','Ubuntu','--',gp,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in batch),timeout=timeout,check=True,text=True,capture_output=True)
        certs=[json.loads(x) for x in p.stdout.splitlines() if x.startswith('[')]
        if [c[0][0] for c in certs]!=batch:
            raise ValueError('ECPP session did not return the exact requested subjects')
        book.update((c[0][0],c) for c in certs)
    file=out/f'AutoSearchPacketF{f}N{seq}.json'
    store(file,{'key':[7,24],'first':f,'proof':tree,'ecpp':{str(q):book[q] for q in sorted(want)}})
    replay=run([sys.executable,'-I','-S','-B',str(HERE/'AutoAbsence.py'),str(file)],timeout=timeout,text=True,capture_output=True)
    receipt={'packet':file.name,'status':replay.returncode,'stderr':replay.stderr}
    if replay.returncode==0:
        receipt['receipt']=json.loads(replay.stdout)
    log=out/f'AutoSearchVerifyF{f}N{seq}.json'; store(log,receipt)
    return {'packet':file.name,'verify_log':log.name,'verified':replay.returncode==0,
            'ecpp_subjects':len(want),'strict_leaf_paths':receipt.get('receipt',{}).get('strict_leaf_paths',[])}


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('frontier',type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--nodes',type=int,default=12)
    p.add_argument('--passes',type=int,default=1,help='maximum preserved retries per prefix')
    p.add_argument('--seconds',type=float,default=6)
    p.add_argument('--wall',type=float,default=180)
    p.add_argument('--max-depth',type=int,default=3,choices=range(MAX_DEPTH+1))
    p.add_argument('--axes',type=int,default=4)
    p.add_argument('--width',type=int,default=20)
    p.add_argument('--ecm-components',type=int,default=5)
    p.add_argument('--ecm-seconds',type=float,default=2)
    p.add_argument('--pack-timeout',type=float,default=90)
    p.add_argument('--gp',default='/home/storm/opt/p19-tools/usr/bin/gp')
    args=p.parse_args()
    if not __debug__ or min(args.nodes,args.passes,args.seconds,args.wall,args.axes,args.width,args.ecm_seconds,args.pack_timeout)<=0 or args.ecm_components<0:
        p.error('invalid budget')
    args.out=args.out.resolve()
    if args.out==HERE.parent or HERE.parent in args.out.parents or (args.out.exists() and any(args.out.iterdir())):
        p.error('output must be a new or empty scratch directory outside all research rounds')
    raw=args.frontier.read_bytes(); queue=[]; seq=0
    for f,path,rows,pending in parse_frontier(json.loads(raw)):
        seq+=1
        heappush(queue,(0,pending,seq,f,path,rows,None))
    args.out.mkdir(parents=True,exist_ok=True)
    cfg=argparse.Namespace(preserve=True,edges=750,head=64,rounds=80,witnesses=450,lookahead=2,
                           seconds=args.seconds,limit=9000,bits=1000,prime_bits=1500,witness_bits=2200,no_bank=True)
    trial=CleanTrial(cfg); ecpp_book={}; visits=defaultdict(int)
    deadline=perf_counter()+args.wall
    report={'input_sha256':sha256(raw).hexdigest(),'initial_open_nodes':len(queue),
            'discovery':{'historical_books':[],'historical_forests':[], 'initial_small_primes_below':30000},
            'budget':{k:v for k,v in vars(args).items() if not isinstance(v,Path)},'nodes':[],'packets':[]}
    for n in range(1,args.nodes+1):
        if not queue or perf_counter()>=deadline:
            break
        layer,pending,_,f,path,rows,prior=heappop(queue)
        visits[f,path]+=1
        ev={'first':f,'path':path,'pending_at_admission':pending,'layer':layer,'visit':visits[f,path]}
        cfg.seconds=min(args.seconds,max(0.01,deadline-perf_counter()))
        rec=trial.search(rows,prior); forest=rec['forest']
        ev['growth']={k:v for k,v in rec.items() if k!='forest'}
        proof=None
        if rec['strict_hint']:
            proof=forest;ev['action']='direct'
        else:
            ev['elliptic_curve_factoring']=factor(rows,trial,forest,args,deadline)
            if any(x['prime_hints'] for x in ev['elliptic_curve_factoring']) and perf_counter()<deadline:
                cfg.seconds=min(args.seconds,deadline-perf_counter())
                rec=trial.search(rows,forest);forest=rec['forest']
                ev['regrowth']={k:v for k,v in rec.items() if k!='forest'}
                if rec['strict_hint']:
                    proof=forest;ev['action']='factoring_then_direct'
            if proof is None and perf_counter()<deadline:
                proof,ev['mask']=masked_try(rows,forest)
                if proof is not None:
                    ev['action']='exact_absence_forest'
            if proof is None and len(path)<args.max_depth and perf_counter()<deadline:
                axes=screen(rows,trial,forest,args,deadline)
                ev['axes']=[{'pivot':q,'domain':list(map(int,ds)),'tail':tail,'screens':floors} for _,q,ds,tail,floors,_ in axes]
                if axes:
                    _,q,ds,tail,floors,closed=axes[0];ev['action']='exact_pivot';ev['chosen_pivot']=q
                    if closed or not ds:
                        proof={'pivot':q,'cases':closed}
                    for h,child in ds.items():
                        if h not in closed:
                            seq+=1
                            heappush(queue,(layer+1,len(ds)-len(closed),seq,f,path+((q,int(h)),),child,forest))
        if proof is not None:
            try:
                result=pack(f,wrap(path,proof),args.out,n,args.gp,ecpp_book,args.pack_timeout)
            except (TimeoutExpired,CalledProcessError,OSError,ValueError) as err:
                result={'first':f,'path':path,'verified':False,'error':f'{type(err).__name__}: {err}'}
            report['packets'].append(result)
        elif 'action' not in ev and visits[f,path]<args.passes and (prior is None or forest!=prior):
            seq+=1
            heappush(queue,(layer+1,pending,seq,f,path,rows,forest))
            ev['action']='retry_preserving_found_forest'
        ev.setdefault('action','no_verified_proposal');report['nodes'].append(ev)
        store(args.out/'AutoSearchReport.json',report)
    store(args.out/'Packets.json',[x['packet'] for x in report['packets'] if x['verified']])
    report['queued_when_stopped']=len(queue)
    report['stop']='node_budget' if len(report['nodes'])==args.nodes else 'deadline' if perf_counter()>=deadline else 'no_queued_nodes'
    store(args.out/'AutoSearchReport.json',report)
    print(json.dumps({'report':'AutoSearchReport.json','nodes':len(report['nodes']),'packets':report['packets'],'stop':report['stop']}))


if __name__=='__main__':
    main()
