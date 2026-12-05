"""Assisted exact (7,24):f2:g1:h=28 or 40, disjoint fourth-axis trials."""
import argparse,json,sys
from concurrent.futures import ThreadPoolExecutor
from math import gcd
from pathlib import Path
from subprocess import run
from time import perf_counter

from TwoEulerScreen import HERE,R9,R6,R3,Z,exact,C,Trial,child_domain,derive,grow,read,store
from AssistTwo import GP,verify
from F22Other import ecm,factors,isprime
from LowTwoSearch import score
from LowTwo import B

SCOPES=('28','40')
FOURTH=563514557


def inner(a,rr,b):
    if not a.parent:return rr,b,''
    rr=child_domain(rr,b,FOURTH)[0][str(a.parent)]
    b,loc=derive(rr,b); assert not loc['reason']
    return rr,b,f'K{a.parent}_'


def state(h):
    _,b,ds,_=exact(); rr=ds[h]; ban,local=derive(rr,b); assert not local['reason']
    return rr,ban,C.State(rr,absent=ban[1:])


def factor(a):
    rr,b,st=state(a.h); z,e=rr[-1]; v=gcd(st.D,C.sigma(z,e))
    source=read(HERE/'TwoEulerScreen.json')['cases'][a.h]['forest']; prime=set(source['roots'])
    for p in prime:
        while v%p==0:v//=p
    out=[]; found=set()
    for n in factors(z,e,v):
        t=perf_counter(); r=ecm(z,e,n,a.seconds,240,130000); out.append([n.bit_length(),sorted(r),round(perf_counter()-t,3)]);found.update(r)
        for p in r:
            while n%p==0:n//=p
        if n>1 and isprime(n):found.add(n)
        print(a.h,out[-1],flush=True)
    assert all(st.D%p==0 and isprime(p) for p in found)
    value={'factors':{f'{z},{e}':sorted(found)},'attempts':out,
           'axes':sorted([[len(k),-p,t,list(k)] for p in found|prime for k,t in [child_domain(rr,b,p)]])}
    store(HERE/f'TwoEulerExtraFactors{a.h}.json',value)
    print(a.h,'axes',[(n,-p,tail) for n,p,tail,_ in value['axes']][:6],flush=True)


def trial(a):
    rr,b,st=state(a.h)
    cfg=argparse.Namespace(tag='Unused',donors=a.donors,no_bank=False,resume=False,preserve=True,
         edges=a.edges,head=96,lookahead=4,witness_bits=2400,prime_bits=2200,bits=a.bits,limit=a.limit,witnesses=1200,rounds=110)
    cfg.factor_source=[p for f in (R3,R3.parent/'Round4',R3.parent/'Round5',R6,R9) for p in f.glob('*Factors.json')]
    t=Trial(cfg)
    for d in (R6,R9,HERE):
        for p in d.glob('*Packet.json'):
            if p.stat().st_size<1600000 and not p.stem.startswith('TwoEulerExtra'):t.visit(read(p))
    t.labels.update(t.book);t.ordered=sorted(t.labels)
    root=HERE/f'TwoEulerExtraFactors{a.h}.json'
    if root.exists():
        for k,vs in read(root)['factors'].items():t.factbook[k]=sorted(set(t.factbook.get(k,()))|set(vs))
    source=read(HERE/'TwoEulerScreen.json')['cases'][a.h]['forest']
    rr,b,tag=inner(a,rr,b); st=C.State(rr,absent=b[1:])
    if a.parent:source=read(HERE/f'TwoEulerExtraTrial{a.h}_{FOURTH}.json')['cases'][str(a.parent)]['forest']
    q=a.pivot
    if q:
        assert st.D%q==0 and isprime(q)
        kids,tail=child_domain(rr,b,q)
    else:kids,tail={'0':rr},None
    p=HERE/f'TwoEulerExtraTrial{a.h}_{tag}{q}.json'; out=read(p) if p.exists() else {'pivot':q,'tail':tail,'domain':list(map(int,kids)),'cases':{}}
    assert (out['pivot'],out['tail'],out['domain'])==(q,tail,list(map(int,kids)))
    for k in reversed(kids):
        if a.only and int(k) not in a.only:continue
        ro=kids[k]; bb,loc=derive(ro,b); old=out['cases'].get(k,{})
        if loc['reason'] or old.get('strict_hint'):continue
        v=grow(t,ro,bb,old.get('forest',source),a.seconds)
        if v['floor']>=old.get('floor',0):out['cases'][k]=v
        store(p,out); print(a.h,k,v['floor'],v['strict_hint'],v['seconds'],flush=True)


def pack(a):
    rr,b,_=state(a.h);q=a.pivot; rr,b,tag=inner(a,rr,b)
    kids,tail=child_domain(rr,b,q) if q else ({'0':rr},None)
    prev=read(HERE/f'TwoEulerExtraTrial{a.h}_{tag}{q}.json'); assert (prev['pivot'],prev['tail'],prev['domain'])==(q,tail,list(map(int,kids)))
    cases={}; want=set()
    for k,v in prev['cases'].items():
        if not v['strict_hint'] or (a.only and int(k) not in a.only):continue
        bor,_=derive(kids[k],b); st0=C.State(kids[k],absent=bor[1:]); f=v['forest']; simple={**f,'owners':[]}
        if score(st0,simple)[0]>B:f=simple
        cases[k]=f;want.update(p for p in f['roots']+[p for p,z in f['owners']] if p>=2**64)
    assert cases
    if q>=2**64:want.add(q)
    have={}
    for i in (2,3,4,5,6,9,10):
        for p in (HERE.parent/f'Round{i}').glob('*.json'):
            if 'Packet' in p.stem or 'Certificate' in p.stem or p.stem.startswith('Batch7ScalingF'):
                have.update({k:v for k,v in read(p).get('ecpp',{}).items() if int(k) in want})
    missing=sorted(want-set(map(int,have))); print('have/missing',len(have),len(missing),flush=True)
    def certify(chunk):
        cp=run(['wsl','-d','Ubuntu','--',GP,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in chunk),text=True,capture_output=True,check=True,timeout=180)
        chains=[json.loads(x) for x in cp.stdout.splitlines() if x.startswith('[')]; assert [c[0][0] for c in chains]==chunk
        return {str(c[0][0]):c for c in chains}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for buf in pool.map(certify,[missing[i:i+10] for i in range(0,len(missing),10)]):have.update(buf)
    root='TwoEulerExtraH'+a.h+a.suffix; tmp=HERE/f'{root}Pending.json'
    node={'pivot':q,'cases':cases} if q else cases['0']
    if a.parent: node={'pivot':FOURTH,'cases':{str(a.parent):node}}
    store(tmp,{'key':[7,24],'first':2,'cases':{'1':{'pivot':Z,'cases':{a.h:node}}},'ecpp':have}); got=verify(tmp)
    tmp.replace(HERE/f'{root}Packet.json');store(HERE/f'{root}Receipt.json',got)
    print(got['sha256'],got['cases']['1']['closed_children'][a.h],flush=True)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['factor','trial','pack']);p.add_argument('h',choices=SCOPES);p.add_argument('--only',nargs='+',type=int);p.add_argument('--pivot',type=int,default=0);p.add_argument('--seconds',type=float,default=8);p.add_argument('--limit',type=int,default=8000);p.add_argument('--edges',type=int,default=1800);p.add_argument('--bits',type=int,default=1900);p.add_argument('--donors',action='store_true');p.add_argument('--suffix',default='');p.add_argument('--parent',type=int);a=p.parse_args(); assert not a.suffix or a.suffix.isalnum(); globals()[a.mode](a)
