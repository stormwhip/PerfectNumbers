"""Discovery only: reusable minimizing-witness forest search under (7,24)."""
import argparse
from collections import defaultdict
from functools import cache
import json
from pathlib import Path
import sys
from time import perf_counter

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round2'))
from Batch7Scaling import B,C,Q,ROOT,child_domain,domain,exact_absence_bound,PrimeRegistry
from sympy import divisors,factorint,isprime,primerange

OPEN=(2,4,6,8,10,12,14,18,22,24,26,30,36,40,42,46,52,58,60)


def store(path,obj):
    temp=path.with_suffix('.tmp')
    temp.write_bytes((json.dumps(obj,separators=(',',':'))+'\n').encode('ascii'))
    temp.replace(path)


def read(path):
    return json.loads(path.read_bytes())


class Trial:
    def __init__(self,args):
        self.a=args
        t=perf_counter()
        sys.path.insert(0,str(ROOT.parent/'LowKeys'))
        from Donors import bank_factors, data, donors
        from Replay import DONOR
        self.bank=bank_factors
        self.labels,adj,self.book=donors() if args.donors else (set(),{}, {})
        self.adj=defaultdict(set,adj)
        files=(list(ROOT.glob('Forest*.json'))+list(ROOT.glob('*/Split*.json'))
               +list(ROOT.glob('Deep72/Completion.json'))+list((HERE.parent/'Round2').glob('LeverageGrow*.json'))
               +list((HERE.parent/'Round2').glob('*Certificate.json'))+list((HERE.parent/'Round2').glob('Batch7ScalingF*.json')))
        if args.donors:
            self.visit(data(DONOR))
        for f in sorted(files):
            self.visit(read(f))
        self.labels.update(primerange(3,30000))
        self.labels.update(self.book)
        self.ordered=sorted(self.labels)
        self.factpath=HERE/f'SevenFactors{args.tag}.json'
        self.factbook={}
        for fp in args.factor_source:
            for k,v in read(fp).items():
                self.factbook[k]=sorted(set(self.factbook.get(k,()))|set(v))
        if args.resume and self.factpath.exists():
            for k,v in read(self.factpath).items():
                self.factbook[k]=sorted(set(self.factbook.get(k,()))|set(v))
        print(f'donors labels={len(self.ordered)} owners={len(self.adj)} ecpp={len(self.book)} factors={len(self.factbook)} wall={perf_counter()-t:.2f}s',flush=True)

    def visit(self,node):
        if isinstance(node,list):
            for v in node:
                self.visit(v)
        elif isinstance(node,dict):
            if isinstance(node.get('roots'),list):
                self.labels.update(p for p in node['roots'] if type(p) is int)
            if isinstance(node.get('owners'),list):
                for pair in node['owners']:
                    if isinstance(pair,list) and len(pair)==2 and all(type(q) is int for q in pair):
                        p,z=pair
                        self.labels.update((p,z)); self.adj[z].add(p)
            if isinstance(node.get('ecpp'),dict):
                for p,chain in node['ecpp'].items():
                    self.book.setdefault(int(p),chain)
            for k,v in node.items():
                if k not in ('roots','owners','ecpp') and isinstance(v,(list,dict)):
                    self.visit(v)

    @cache
    def primehint(self,p):
        return p>2 and bool(isprime(p))

    @cache
    def certified(self,p):
        if p<2**64:
            return C.pc.prime64(p)
        if p not in self.book:
            return False
        try:
            return PrimeRegistry({str(p):self.book[p]})(p)
        except (AssertionError,ValueError):
            return False

    @cache
    def factors(self,z,e):
        a=self.a
        s=C.sigma(z,e)
        k=f'{z},{e}'
        found={p for p in self.factbook.get(k,()) if s%p==0 and self.primehint(p)}
        found.update(p for p in self.ordered if s%p==0 and self.primehint(p))
        if not a.no_bank:
            try:
                found.update(p for p in self.bank(z,e) if s%p==0 and self.primehint(p))
            except FileNotFoundError:
                pass
        parts={1:z-1}
        for d in divisors(e+1)[1:]:
            n=z**d-1
            for h,v in parts.items():
                if d%h==0:
                    n//=v
            parts[d]=n
            for p in found|{2}:
                while n%p==0:
                    n//=p
            if n<=1:
                continue
            if n.bit_length()<=a.prime_bits and self.primehint(n):
                found.add(n)
            elif n.bit_length()<=a.bits and a.limit:
                try:
                    fs=factorint(n,limit=a.limit,use_ecm=False)
                except ValueError:
                    fs=()
                found.update(int(p) for p in fs if int(p).bit_length()<=a.prime_bits and self.primehint(int(p)))
        if found:
            self.factbook[k]=sorted(found)
        return found

    def roots(self,rows,state):
        blocked=set(state.rows)|set(state.bad)|{2}
        fac={p for z,e in rows for p in self.factors(z,e)}
        return sorted(p for p in fac-blocked if state.D%p==0)

    def seed(self,rows,state,prior,preserve=False):
        blocked=set(state.rows)|set(state.bad)|{2}
        roots=self.roots(rows,state)
        if prior:
            queue=roots+prior['roots']+[p for p,z in prior['owners']]
            roots=sorted({p for p in queue if p not in blocked and state.D%p==0})
        seen=set(roots)|blocked
        queue=roots[:]
        owners=[]
        adj=self.adj
        if prior:
            adj=defaultdict(set,{z:set(v) for z,v in adj.items()})
            for p,z in prior['owners']:
                adj[z].add(p)
        if prior and preserve:
            for p,z in prior['owners']:
                if p not in seen and z in seen-blocked and state.D%p and self.primehint(p):
                    seen.add(p); queue.append(p); owners.append([p,z])
        if self.a.edges:
            for z in queue:
                for p in sorted(adj.get(z,())):
                    if len(owners)>=self.a.edges:
                        return roots,owners
                    if p not in seen and state.D%p and self.primehint(p):
                        seen.add(p); queue.append(p); owners.append([p,z])
        if prior and not preserve:
            for p,z in prior['owners']:
                if p not in seen and z in seen-blocked and state.D%p and self.primehint(p):
                    seen.add(p); owners.append([p,z])
        return roots,owners

    def search(self,rows,prior=None):
        a=self.a; t=perf_counter(); s=C.State(rows)
        roots,edges=self.seed(rows,s,prior,a.preserve)
        seen=set(roots)|{p for p,z in edges}|set(s.rows)|set(s.bad)|{2}
        examined=set(); best_v=0; best=None; floors=[]; stalled=0
        if prior and a.preserve:
            # A prior on a different exact prefix may have promoted roots or
            # made owners exact. Never score that unadapted state as a proof.
            try:
                C.validate_forest(s,prior['roots'],prior['owners'],prior['head'],self.primehint)
            except ValueError:
                pass
            else:
                best=prior
                best_v=C.Forest(s,prior['roots'],prior['owners'],prior['head']).lower()[0]
        for i in range(a.rounds+1):
            ff=C.Forest(s,roots,edges,a.head,record=True)
            v,mark=ff.lower()
            floor=len(str(v))-1
            floors.append(floor)
            if v>best_v:
                best={'roots':roots[:],'owners':edges[:],'head':a.head}; best_v=v
            if v>B or i==a.rounds or perf_counter()-t>=a.seconds or len(examined)>=a.witnesses:
                break
            witness=sorted(ff.witness(mark),key=lambda w:(-w[2],w[0]))
            added=0
            for z,e,c in witness:
                for h in ([e] if c>1 else [])+([e+2*k for k in range(1,a.lookahead+1)] if stalled else []):
                    if (z,h) in examined or z.bit_length()*h>a.witness_bits or not C.permitted(z,h,s.bad):
                        continue
                    if perf_counter()-t>=a.seconds or len(examined)>=a.witnesses:
                        break
                    examined.add((z,h))
                    for p in sorted(self.factors(z,h)-seen):
                        seen.add(p); added+=1
                        if s.D%p==0:
                            roots.append(p)
                        else:
                            edges.append([p,z])
            if not added:
                if stalled or not a.lookahead:
                    break
                stalled=1
        cold_roots=[p for p in best['roots'] if self.certified(p)]
        live=set(cold_roots); cold_edges=[]
        for p,z in best['owners']:
            if z in live and self.certified(p):
                cold_edges.append([p,z]); live.add(p)
        head=best['head']
        C.validate_forest(s,cold_roots,cold_edges,head,self.certified)
        cold=C.Forest(s,cold_roots,cold_edges,head).lower()[0]
        if cold>B:
            assert cold==exact_absence_bound(rows,cold_roots,cold_edges,head,(19,),B)
        return {'floors':floors,'best_floor':len(str(best_v))-1,'strict_hint':best_v>B,
                'cold_floor':len(str(cold))-1,'cold_strict':cold>B,'witnesses':len(examined),
                'seconds':round(perf_counter()-t,4),'forest':best}


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('first',nargs='+',type=int)
    p.add_argument('--tag',required=True)
    p.add_argument('--axis',type=int)
    p.add_argument('--only',type=int,nargs='+')
    p.add_argument('--split',action='store_true')
    p.add_argument('--donors',action='store_true')
    p.add_argument('--no-bank',action='store_true')
    p.add_argument('--resume',action='store_true')
    p.add_argument('--preserve',action='store_true',help='retain eligible witness owners before filling donor edges')
    p.add_argument('--factor-source',type=Path,nargs='*',default=[])
    p.add_argument('--limit',type=int,default=6000)
    p.add_argument('--bits',type=int,default=1300)
    p.add_argument('--prime-bits',type=int,default=1500)
    p.add_argument('--witness-bits',type=int,default=2000)
    p.add_argument('--rounds',type=int,default=25)
    p.add_argument('--witnesses',type=int,default=180)
    p.add_argument('--seconds',type=float,default=16)
    p.add_argument('--edges',type=int,default=750)
    p.add_argument('--head',type=int,default=64)
    p.add_argument('--lookahead',type=int,default=0)
    a=p.parse_args()
    if not a.tag.isalnum() or not set(a.first)<=set(OPEN)&set(domain()[0]) or (a.axis and len(a.first)!=1) or (a.only and not (a.axis or a.split)):
        p.error('bad tag or scope')
    trial=Trial(a)
    out=HERE/f'SevenTrial{a.tag}.json'
    book=read(out) if a.resume and out.exists() else {'config':{**vars(a),'factor_source':list(map(str,a.factor_source))},'records':{}}

    def checkpoint(f,g,rec):
        store(out,book); store(trial.factpath,trial.factbook)
        print(f,g,{k:v for k,v in rec.items() if k!='forest'},flush=True)

    for f in a.first:
        rr=[(7,24),(Q,f)]; state=C.State(rr)
        rec=book['records'].setdefault(str(f),{})
        if not a.axis:
            prev=rec.get('direct',{})
            if not prev.get('strict_hint'):
                rec['direct']=trial.search(rr,prev.get('forest'))
                checkpoint(f,'direct',rec['direct'])
        if a.axis or a.split and not rec['direct']['strict_hint']:
            roots=trial.roots(rr,state) if a.axis else rec['direct']['forest']['roots']
            if a.axis:
                assert a.axis in roots or trial.primehint(a.axis) and state.D%a.axis==0
            pivots=[(q,*child_domain(rr,(19,),q)) for q in ([a.axis] if a.axis else sorted(roots,reverse=True)[:5])]
            q,ds,tail=min(pivots,key=lambda x:(len(x[1]),-x[0]))
            split=rec.setdefault('split',{'pivot':q,'tail':tail,'domain':list(map(int,ds)),'cases':{}})
            assert (q,tail,list(map(int,ds)))==(split['pivot'],split['tail'],split['domain'])
            if a.only and not set(a.only)<=set(split['domain']):
                p.error(f'--only outside domain {split["domain"]}')
            for g,rows in ds.items():
                prev=split['cases'].get(g,{})
                if (not a.only or int(g) in a.only) and not prev.get('strict_hint'):
                    split['cases'][g]=trial.search(rows,prev.get('forest',rec.get('direct',{}).get('forest')))
                    checkpoint(f,g,split['cases'][g])
            store(out,book)


if __name__=='__main__':
    main()
