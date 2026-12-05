"""Scoped assisted f18:g6:h6:k10/k12 fifth growth and cold certification."""
import argparse,json,sys
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from math import gcd
from pathlib import Path
from subprocess import run
from types import SimpleNamespace

H=Path(__file__).resolve().parent;R=H.parent;R10=R/'Round10'
from SixNestedScreen import eng,C,Q,P,Z,Trial,child_domain,read,store,fourth_closed
from EighteenSixPack import certify
from F22Other import ecm,factors,isprime
K=1792027833325577


def load(a):
    pfx=child_domain([(7,24),(Q,18)],(19,),P)[0]['6']
    r=child_domain(pfx,(19,),Z)[0]['6'];r=child_domain(r,(19,),K)[0][str(a.k)]
    j=read(H/'SixNestedScreenNear6.json')[f'6/{a.k}'];assert j['rows']==list(map(list,r))
    return r,j


def factor(a):
    r,j=load(a);s=C.State(r); d=s.D
    for p in j['forest']['roots']:
        while d%p==0:d//=p
    q,e=r[-1]; roots=set(j['forest']['roots']);book={}; attempts=[]
    for n in factors(q,e,gcd(d,C.sigma(q,e))):
        ff=ecm(q,e,n,a.seconds,330,a.b1);print(a.k,n.bit_length(),sorted(ff),flush=True)
        for p in ff:
            while n%p==0:n//=p
        if n>1 and isprime(n):ff.add(n)
        attempts.append([q,e,n.bit_length(),sorted(ff)]); roots.update(ff);book.setdefault(f'{q},{e}',[]).extend(sorted(ff))
    store(H/f'SixLastLowFactors{a.k}.json',{'book':book,'axes':sorted([len(ds),-p,t,list(ds)] for p in roots for ds,t in [child_domain(r,(19,),p)]),'attempts':attempts})


def trial(a):
    r,j=load(a);q=a.pivot
    ds,t=child_domain(r,(19,),q) if q else ({'0':r},None)
    if q:assert isprime(q)
    cfg=SimpleNamespace(donors=a.donors,no_bank=False,resume=False,preserve=True,tag='Unused',
            factor_source=[p for i in (3,4,5,6,9,10,11) for p in (R/f'Round{i}').glob('*Factors.json') if not p.stem.startswith('SixLastLow')],
            rounds=120,witnesses=1200,witness_bits=2700,seconds=a.seconds,head=96,edges=a.edges,limit=a.limit,bits=1800,prime_bits=1700,lookahead=5)
    tr=Trial(cfg)
    for p in H.glob('SixLastLowFactors*.json'):
        for k,vs in read(p)['book'].items():tr.factbook[k]=sorted(set(tr.factbook.get(k,()))|set(vs))
    dest=H/f'SixLastLowTrial{a.k}P{q}.json'; sig={'pivot':q,'domain':list(ds),'tail':t};out=read(dest) if dest.exists() else {**sig,'cases':{}}
    assert all(out[k]==v for k,v in sig.items())
    for k in reversed(ds):
        if a.only and int(k) not in a.only:continue
        rr=ds[k];old=out['cases'].get(k,{})
        if old.get('strict'):continue
        absent=tuple(sorted(eng.derive_absences(rr)))
        if len(absent)>1 or fourth_closed(rr,q if q else K):
            out['cases'][k]={'strict':True,'arithmetic':True};store(dest,out);print(a.k,k,'arithmetic',flush=True);continue
        eng.LowFourSearch.BAD=(19,)+absent; previous=C.State
        def local(rows,**kwargs):return previous(rows,absent=absent)
        C.State=local
        try:v=eng.LowFourSearch.grow(tr,rr,old.get('forest',j['forest']))
        finally:C.State=previous
        if v['floor']>=old.get('floor',0):out['cases'][k]={**v,'rows':rr,'absent':list(absent)}
        store(dest,out); print(a.k,k,v['floor'],v['strict'],v['seconds'],flush=True)


def pack(a):
    q=a.pivot;r,_=load(a); ds,t=child_domain(r,(19,),q) if q else ({'0':r},None)
    x=read(H/f'SixLastLowTrial{a.k}P{q}.json');assert (x['domain'],x['tail'])==(list(ds),t)
    cases={};want={P}
    if q>=2**64:want.add(q)
    from LowTwoSearch import compact
    for k,v in x['cases'].items():
        if not v['strict'] or v.get('arithmetic') or (a.only and int(k) not in a.only):continue
        rows=ds[k];assert v['rows']==list(map(list,rows)); f=v['forest'];ab=v['absent']
        if C.Forest(C.State(rows,absent=tuple(ab)),f['roots'],[],f['head']).lower()[0]>10**2400:f={**f,'owners':[]}
        if a.compact:f=compact(rows,(19,*ab),f,160)
        want.update(p for p in f['roots']+[p for p,z in f['owners']] if p>=2**64)
        cases[k]={'forest':f,'absent':ab} if ab else f
    assert cases
    sub={'pivot':q,'cases':cases} if q else cases['0']
    have={}
    for j in (2,3,4,5,6,9,10,11):
        for p in (R/f'Round{j}').glob('*.json'):
            if 'Packet' in p.stem or p.stem.startswith(('SixNestedEcpp','EighteenSixEcpp','Batch7ScalingF','SevenF','CompulsoryF')):
                obj=read(p)
                if isinstance(obj,dict): have.update({k:v for k,v in obj.get('ecpp',obj if p.stem.endswith('Ecpp') else {}).items() if k.isdigit() and int(k) in want})
    if a.donors:
        from SevenSearch import ROOT
        sys.path.insert(0,str(ROOT.parent/'LowKeys'))
        from Donors import donors
        from BigPrime import PrimeRegistry
        for p,c in donors()[2].items():
            if p not in want or str(p) in have:continue
            try:
                if PrimeRegistry({str(p):c})(p):have[str(p)]=c
            except (AssertionError,ValueError):pass
    miss=sorted(want-set(map(int,have))); print('ECPP have/missing',len(have),len(miss),flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for book in pool.map(certify,[miss[i:i+10] for i in range(0,len(miss),10)]):have.update(book)
    out=f'SixLastLowK{a.k}P{q}{a.tag}'
    path=H/f'{out}Pending.json';store(path,{'key':[7,24],'first':18,'proof':{'pivot':P,'cases':{'6':{'pivot':Z,'cases':{'6':{'pivot':K,'cases':{str(a.k):sub}}}}}},'ecpp':have})
    c=run([sys.executable,'-I','-S','-B',str(H/'SixNestedReplay.py'),str(path)],capture_output=True,text=True,check=True,timeout=650)
    ans=json.loads(c.stdout); path.replace(H/f'{out}Packet.json');store(H/f'{out}Receipt.json',ans)
    print(ans['patch']['sha256'],[p for p in ans['remaining_under_g6'] if p[0][1]==6 and p[1][1]==a.k],flush=True)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    sys.path.insert(0,str(R/'Round6'))
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('factor','trial','pack'));p.add_argument('k',type=int,choices=(10,12));p.add_argument('--pivot',type=int,default=0);p.add_argument('--seconds',type=float,default=7);p.add_argument('--b1',type=int,default=145000);p.add_argument('--only',nargs='+',type=int);p.add_argument('--edges',type=int,default=3000);p.add_argument('--limit',type=int,default=10000);p.add_argument('--donors',action='store_true');p.add_argument('--compact',action='store_true');p.add_argument('--tag',default='');a=p.parse_args();assert not a.tag or a.tag.isalnum();globals()[a.mode](a)
