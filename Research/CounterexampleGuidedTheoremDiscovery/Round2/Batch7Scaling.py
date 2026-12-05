"""Short-budget exact-fiber screen for (7,24), following LeverageGrow witnesses."""
import argparse
from collections import defaultdict
from functools import cache
import json
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / 'Dec04Frontier2400/Root724'
sys.path.insert(0, str(ROOT))
from Replay import B, C, Q, exact_absence_bound, domain, PrimeRegistry, require
from Recheck import child_domain

OPEN = (2,4,6,8,10,12,14,18,20,22,24,26,30,32,34,36,40,42,46,52,58,60)
HEAD = 64


def screen(args):
    from sympy import divisors, factorint, isprime, primerange
    sys.path.insert(0, str(ROOT.parent/'LowKeys'))
    from Donors import bank_factors, data, donors
    from Replay import DONOR
    start = perf_counter()
    labels, raw_adj, book = donors() if not args.local else (set(), {}, {})
    adj = defaultdict(set, raw_adj)

    def visit(obj):
        if type(obj) is list:
            for item in obj:
                visit(item)
        elif type(obj) is dict:
            labels.update(obj.get('roots', []))
            for q,z in obj.get('owners', []):
                adj[z].add(q)
                labels.update((q,z))
            for q,chain in obj.get('ecpp',{}).items():
                book.setdefault(int(q),chain)
            for k,v in obj.items():
                if k not in {'roots','owners','ecpp'} and type(v) in (dict,list):
                    visit(v)

    if not args.local:
        visit(data(DONOR))
    for path in sorted(ROOT.glob('Forest*.json')) + [ROOT/'Novel'/f'Split{f}.json' for f in (16,28,78,82)]:
        visit(json.loads(path.read_bytes()))
    labels.update(book)
    labels.update(primerange(3, 30000))
    labels.update((2551,2801))
    labels = sorted(labels)
    print(f'loaded {len(labels)} labels / {len(adj)} owners / {len(book)} ECPP in {perf_counter()-start:.2f} s',flush=True)

    @cache
    def prime_hint(p):
        return p > 2 and bool(isprime(p))

    @cache
    def bank(q,e):
        if args.no_bank:
            return ()
        try:
            return bank_factors(q,e)
        except FileNotFoundError:
            return ()

    @cache
    def small_factors(q,e):
        # Integer cyclotomic evaluation prevents paying the full bit bound for each component.
        # Keep only certified-or-probable-prime labels, never a composite residual.
        parts = {1:q-1}
        found = {int(p) for p in bank(q,e) if p.bit_length()<=args.prime_bits and prime_hint(p)}
        for d in map(int,divisors(e+1)[1:]):
            s = q**d-1
            for h,z in parts.items():
                if d%h==0:
                    s //= z
            parts[d] = s
            for p in found:
                while s%p==0:
                    s//=p
            if s<=1:
                continue
            if s.bit_length()<=args.prime_bits and prime_hint(s):
                found.add(s)
            elif s.bit_length()<=args.bits and args.limit:
                try:
                    fs = factorint(s,limit=args.limit,use_ecm=False)
                except ValueError:
                    continue
                found.update(int(p) for p in fs if int(p).bit_length()<=args.prime_bits and prime_hint(int(p)))
        return found

    @cache
    def sigma_labels(q,e):
        s = C.sigma(q,e)
        return {p for p in labels if s%p==0 and prime_hint(p)} | {p for p in small_factors(q,e) if s%p==0}

    @cache
    def certified(p):
        return (C.pc.prime64(p) if p<2**64 else p in book and verify_book(p))

    def verify_book(p):
        try:
            return PrimeRegistry({str(p):book[p]})(p)
        except (AssertionError,ValueError):
            return False

    def seed(state,rows,base_roots=()):
        blocked=set(state.rows)|set(state.bad)|{2}
        roots=sorted({p for q,e in rows for p in sigma_labels(q,e) if p not in blocked and state.D%p==0} | {p for p in base_roots if p not in blocked and state.D%p==0})
        seen=set(roots)|blocked
        queue=roots[:]
        owners=[]
        for z in queue:
            for p in sorted(adj.get(z,()))[:args.fanout]:
                if len(owners)>=args.edges:
                    return roots,owners
                if p not in seen and state.D%p and prime_hint(p):
                    seen.add(p)
                    queue.append(p)
                    owners.append([p,z])
        return roots,owners

    def growth(rows, roots_from_parent=()):
        t=perf_counter()
        st=C.State(rows)
        roots,owners=seed(st,rows,roots_from_parent)
        seen=set(roots)|{p for p,z in owners}|set(st.rows)|set(st.bad)|{2}
        examined=set()
        floors=[]
        best=None
        best_value=0
        for i in range(args.rounds+1):
            ff=C.Forest(st,roots,owners,HEAD,record=True)
            value,mark=ff.lower()
            floors.append(len(str(value))-1)
            if value>best_value:
                best={'roots':roots[:],'owners':owners[:],'head':HEAD}
                best_value=value
            if value>B or i==args.rounds or perf_counter()-t>=args.seconds:
                break
            new=[]
            for z,e,c in sorted(ff.witness(mark),key=lambda row:(-row[2],row[0])):
                if c<2 or (z,e) in examined or z.bit_length()*e>args.witness_bits:
                    continue
                if perf_counter()-t>=args.seconds or len(examined)>=args.witnesses:
                    break
                examined.add((z,e))
                for p in sorted(sigma_labels(z,e)-seen):
                    seen.add(p)
                    if st.D%p==0:
                        roots.append(p)
                    else:
                        new.append([p,z])
            if not new and len(roots)==len(ff.roots):
                break
            owners.extend(new)
        rt=[p for p in best['roots'] if certified(p)]
        live=set(rt)
        ed=[]
        for p,z in best['owners']:
            if z in live and certified(p):
                ed.append([p,z]); live.add(p)
        C.validate_forest(st,rt,ed,HEAD,certified)
        a=C.Forest(st,rt,ed,HEAD).lower()[0]
        b=exact_absence_bound(rows,rt,ed,HEAD,(19,),B)
        require(a==b,'cold recurrence mismatch')
        return {'floors':floors,'best_floor':len(str(best_value))-1,'strict_hint':best_value>B,
                'cold_floor':len(str(a))-1,'cold_strict':a>B,'cold_roots':len(rt),'cold_edges':len(ed),
                'missing_big':len({p for p in best['roots']+[p for p,z in best['owners']] if p>=2**64 and not certified(p)}),
                'witnesses':len(examined),'seconds':round(perf_counter()-t,4)},best

    output=HERE/f'Batch7Scaling{args.tag}.json'
    contents={'config':vars(args),'records':{}}
    for f in args.first:
        rows=[(7,24),(Q,f)]
        report,forest=growth(rows)
        pivots=[]
        for q in sorted(forest['roots'],reverse=True)[:args.pivots]:
            ds,t=child_domain(rows,(19,),q)
            pivots.append({'q':q,'n':len(ds),'domain':list(map(int,ds)),'tail':t,'certified':certified(q)})
        report['pivots']=pivots
        contents['records'][str(f)]=report
        if report['strict_hint']:
            report['candidate']=forest
        print(f,f"best={report['best_floor']} cold={report['cold_floor']} strict={report['strict_hint']}/{report['cold_strict']} sec={report['seconds']}",[(len(str(p['q'])),p['n']) for p in pivots],flush=True)
        if args.split and pivots and not report['strict_hint']:
            # Choose smallest exact domain; break ties in favor of larger q.
            pivot=min(pivots,key=lambda p:(p['n'],-p['q']))
            ds,_=child_domain(rows,(19,),pivot['q'])
            cases={}
            report['split']={'pivot':pivot,'cases':cases}
            for g,rr in ds.items():
                cr,cf=growth(rr,forest['roots'])
                if cr['strict_hint']:
                    cr['candidate']=cf
                cases[g]=cr
                print(f, g, f"best={cr['best_floor']} cold={cr['cold_floor']} strict={cr['strict_hint']}/{cr['cold_strict']} sec={cr['seconds']}",flush=True)
                output.write_text(json.dumps(contents,indent=2)+'\n',encoding='ascii')
        output.write_text(json.dumps(contents,indent=2)+'\n',encoding='ascii')


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('first',type=int,nargs='*',default=OPEN)
    p.add_argument('--tag',default='Screen')
    p.add_argument('--limit',type=int,default=600)
    p.add_argument('--bits',type=int,default=850)
    p.add_argument('--prime-bits',type=int,default=950)
    p.add_argument('--witness-bits',type=int,default=1200)
    p.add_argument('--rounds',type=int,default=2)
    p.add_argument('--witnesses',type=int,default=16)
    p.add_argument('--seconds',type=float,default=1)
    p.add_argument('--edges',type=int,default=500)
    p.add_argument('--fanout',type=int,default=100)
    p.add_argument('--pivots',type=int,default=3)
    p.add_argument('--no-bank',action='store_true')
    p.add_argument('--local',action='store_true')
    p.add_argument('--split',action='store_true')
    args=p.parse_args()
    require(type(args.tag) is str and args.tag.isalnum(),'invalid output tag')
    require(set(args.first)<=set(OPEN) and set(OPEN)<=set(domain()[0]),'invalid first fiber')
    screen(args)


if __name__=='__main__':
    main()
