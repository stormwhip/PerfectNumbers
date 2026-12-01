"""Proof discovery for the exact optional-support partition of one (7,12) cell."""
from pathlib import Path
import argparse,sys
from datetime import datetime,timedelta,timezone
from itertools import combinations
from functools import cache
from fractions import Fraction as F
from math import gcd,prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from DomainCore import B, State, Fact, parent_rows, first_over, least_candidate, sig, val, sieve, prime64, floor10, must
from ForestCore import score, validate, transplant, make_checker
from VerifyCompact import data
from VerifyBatch import donor_sets,scoped,load,save
from ShortSplit import sources


def over(s,r,excluded,minpay):
    """Every actual root may spend Euler only once; optional supports are forced here."""
    n=s.abundancy_fixed(); lo=F(*n); excluded=tuple(excluded)
    support=[p for p in r if p not in s.rows]
    cand=[]; expr=[]
    for p in support:
        h=max(1,val(s.D,p)); caps=tuple(m for q,m in s.capacity_mods if p!=q)
        ceiling=first_over(p,B//(s.X*(s.D//p**val(s.D,p))),h)-1
        ev=least_candidate(p,h,2,excluded,caps,ceiling)
        od=least_candidate(p,h,4,excluded,caps,ceiling) if p%4==1 and not s.fixed_euler else None
        expr.append((ev,od)); cand.append(p)
    test=[None]+[i for i,e in enumerate(expr) if e[1] is not None]
    scores=[]
    for special in test:
        ws=[(p,e[i==special]) for i,(p,e) in enumerate(zip(cand,expr))]
        if any(e is None for _,e in ws):continue
        m=prod(p**e for p,e in ws)
        if minpay*m>B:continue
        ratio=lo*F(prod(sig(p,e) for p,e in ws),m)
        if ratio<=2: scores.append(ratio)
    return None if not scores else min(scores)


class PresentState(State):
    def __init__(self,rows,ban,present):
        super().__init__(rows,ban)
        self.present=tuple(present)
        # Charge optional components (which are assumed present) exactly once;
        # this materializes their minimum compulsory valuations as roots.
        self.D*=prod(p for p in present if self.D%p and p not in self.rows)
        self.conflict=self.conflict or any(p in self.ban for p in present)


def branches(rows,support,P):
    bare=State(rows); owed={p for p in P if p not in bare.rows and bare.D%p==0}
    uncertain=[p for p in support if p not in owed and p not in bare.rows]
    for mask in range(1<<len(uncertain)):
        yes=[p for j,p in enumerate(uncertain) if mask>>j&1]; no=[p for p in uncertain if p not in yes]
        neg=list(dict.fromkeys((19,5,*no)))
        o=over(bare,sorted(owed|set(yes)),neg,bare.X)
        if o is None: yield mask,yes,None,None; continue
        # Test potential extra exclusions after each support decision. For a
        # candidate prime, add it to the genuine offered support; if even its
        # minimum v and Euler position is impossible, it cannot be present.
        for q in P:
            if q in owed or q in bare.rows or q in neg or q in yes:continue
            if over(bare,sorted(owed|set(yes)|{q}),neg,bare.X) is None: neg.append(q)
        yield mask,yes,neg,o


def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--tag',default='42,2,66'); ap.add_argument('--exp',type=int,default=1)
    ap.add_argument('--axis',type=int,nargs='*',default=(11,13,17)); ap.add_argument('--seconds',type=int,default=4500)
    ap.add_argument('--name',default='Support66Euler.json.gz'); ap.add_argument('--head',type=int,default=128); ap.add_argument('--depth',type=int,default=9)
    ap.add_argument('--verify',action='store_true'); ap.add_argument('--patch',action='store_true'); a=ap.parse_args(); ds=data(); rat=tuple(sieve(100));
    if a.verify:
        x=load(scoped(a.name)); a.tag,a.exp,a.axis=x['tag'],x['h'],x['axis']
        r=ds[a.tag]; rows=parent_rows(a.tag)+[(r['pivot'],a.exp)]; ck=make_checker(x['ecpp']); seen=set(); win=0; live=[]
        must(a.exp in r['ordinary']+r['Euler'] and len(a.axis)==len(set(a.axis))<=8 and all(prime64(p) and p in rat and p not in (5,19) for p in a.axis),'scope')
        for i,yes,ban,o in branches(rows,a.axis,rat):
            if o is None:
                must(str(i) not in x['forests'],'forest on proved impossible support'); win+=1; continue
            if str(i) not in x['forests']: live.append((i,yes,ban)); continue
            c=x['forests'][str(i)]; st=PresentState(rows,ban,yes); rs,es,head=c['roots'],c['edges'],c['head']
            validate(st,rs,es,head,ck); v=score(st,rs,es,head)
            must(v>B and floor10(v)==c['floor'],'support forest',i,yes)
            seen.add(str(i)); win+=1
        must(seen==set(x['forests']),'outside support'); print('PASS verified supports',win,'remaining',live,flush=True); return
    deadline=min(datetime.now(timezone.utc)+timedelta(seconds=a.seconds),datetime.fromisoformat('2026-12-02T07:00:00+08:00'))
    es,_,bank,ec,old=donor_sets(); rt,cs,z=sources(('Final66EulerRaw.json.gz.primes.gz','Nested16LeafGrowth.json.gz.primes.gz','CloseEulerRaw.json.gz.primes.gz','DeepGrowSecond.json.gz.primes.gz','Close66Raw.json.gz.primes.gz','CloseOrdinaryRaw.json.gz.primes.gz','AtomPrimeBank.json.gz','ShortPrimeBank.json.gz'))
    ec.update(cs); bank.update(rt); pool=Fact(set(sieve(50_000))|bank); hints=z+es; ck0=make_checker(ec)
    @cache
    def ck(n):
        try: return ck0(n)
        except (ValueError,TypeError,IndexError,KeyError): return False
    r=ds[a.tag]; rows=parent_rows(a.tag)+[(r['pivot'],a.exp)]; out={'tag':a.tag,'h':a.exp,'axis':a.axis,'forests':{},'ecpp':{}}
    for i,yes,ban,o in branches(rows,a.axis,rat):
        if datetime.now(timezone.utc)>=deadline: break
        if o is None:
            print('abundance',i,yes,flush=True); continue
        st=PresentState(rows,ban,yes); force,_=pool.split(st.D); rs=sorted(p for p in force if p not in st.ban and ck(p))
        rs,edges=transplant(st,rs,hints,maxdepth=a.depth or None); n,act=score(st,rs,edges,a.head,trace=True)
        print('support',i,yes,ban,'floor',floor10(n),'roots',len(rs),'edges',len(edges),flush=True)
        if n<=B: continue
        rs,kept=transplant(st,rs,[e for e in edges if e in act and all(ck(p) for p in e)]); n=score(st,rs,kept,a.head)
        if n<=B:continue
        validate(st,rs,kept,a.head,ck)
        out['forests'][str(i)]={'roots':rs,'edges':kept,'head':a.head,'floor':floor10(n)}
        out['ecpp'].update({str(p):ec[str(p)] for p in rs+[p for p,_ in kept] if p>=2**64}); save(scoped(a.name),out)
    save(scoped(a.name),out)

if __name__=='__main__':main()
