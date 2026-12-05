"""Assisted completion attempt for the exact Round6 low-two residual."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from subprocess import run
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
R6 = HERE.parent/'Round6'
sys.path.insert(0,str(R6))
from LowTwo import B,BASE,C,FIRST,P,child_domain,derive,inventory,verify
from LowTwoSearch import GP,R3,Trial,grow,read,score,select,store

RESIDUAL=(1,2,4,12,16,18,28)
TRIAL=HERE/'AssistTwoTrial.json'
PACKET=HERE/'AssistTwoPacket.json'
RECEIPT=HERE/'AssistTwoReceipt.json'


def pack(stage, workers):
    residual_pack=set(stage)!={4}
    packet_path=HERE/'AssistTwoResidualPacket.json' if residual_pack else PACKET
    receipt_path=HERE/'AssistTwoResidualReceipt.json' if residual_pack else RECEIPT
    # Use the whole graph. No prime discovery or entropy enters cold replay.
    initial=read(R6/'LowTwoTrial.json')
    old=read(TRIAL) if TRIAL.exists() else {'direct':{},'nested':{}}
    cases={g:r['forest'] for g,r in old['direct'].items() if r['strict_hint'] and int(g) in stage}
    for g in sorted(set(stage)-set(map(int,cases))):
        a=initial['nested'].get(str(g)); b=old['nested'].get(str(g)); branch=b or a
        if branch is None: continue
        q=branch['pivot']; c={}
        for item in (a,b):
            if item and item['pivot']==q:
                c.update({h:r['forest'] for h,r in item['cases'].items() if r['strict_hint']})
        if c: cases[str(g)]={'pivot':q,'cases':c}
    need=set()
    def scan(node):
        if 'pivot' in node:
            need.add(node['pivot'])
            for c in node['cases'].values(): scan(c)
        else:
            need.update(node['roots']); need.update(p for p,q in node['owners'])
    for node in cases.values(): scan(node)
    need={n for n in need if n>=2**64}
    book={}
    for folder in (R3,HERE.parent/'Round4',HERE.parent/'Round5',R6,HERE,HERE.parents[1]/'Dec04Frontier2400/Root724'):
        for fp in folder.glob('*.json'):
            dat=read(fp)
            if isinstance(dat,dict) and isinstance(dat.get('ecpp'),dict):
                book.update({str(k):v for k,v in dat['ecpp'].items() if int(k) in need})
    missing=sorted(need-set(map(int,book)))
    print('certificate subjects',len(need),'missing',len(missing),'case keys',list(cases),flush=True)
    def cert(z):
        cp=run(['wsl','-d','Ubuntu','--',GP,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({p}));\n' for p in z),capture_output=True,text=True,check=True,timeout=240)
        chains=[json.loads(s) for s in cp.stdout.splitlines() if s.startswith('[')]
        assert [ch[0][0] for ch in chains]==z,cp.stderr
        return {str(ch[0][0]):ch for ch in chains}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for result in pool.map(cert,[missing[i:i+12] for i in range(0,len(missing),12)]):
            book.update(result)
    pending=HERE/'AssistTwoPending.json'
    store(pending,{'key':[7,24],'first':2,'cases':cases,'ecpp':book})
    print('packet ready; beginning exact dual replay',flush=True)
    receipt=verify(pending)
    assert set(receipt['new_closed'])<=set(RESIDUAL)
    assert receipt['pivot']==4272842480606632570224757 and receipt['bare_tail']==96
    receipt['combined_residual']=sorted(set(RESIDUAL)-set(receipt['new_closed']))
    pending.replace(packet_path); store(receipt_path,receipt)
    print('new',receipt['new_closed'],'combined residual',receipt['combined_residual'],'sha256',receipt['sha256'],flush=True)


def normalized(path):
    """Verified LowTwo-specific proof normalized to the standard ledger shape."""
    checked=verify(Path(path))
    def walk(row):
        if 'pivot' not in row:
            if 'floor' in row:
                return {k:row[k] for k in ('floor','roots','owners')}
            return {'strict_arithmetic':True} if row['closed'] else None
        cases={str(h):{'strict_arithmetic':True} for h in row['absence_closed']}
        cases.update({h:y for h,x in row['closed_children'].items() if (y:=walk(x)) is not None})
        return {'pivot':row['pivot'],'domain':row['original_domain'],'tail':row['bare_tail'],'cases':cases}
    tree={'pivot':checked['pivot'],'domain':checked['original_domain'],'tail':checked['bare_tail'],
          'cases':{str(g):{'strict_arithmetic':True} for g in checked['inherited_closed']}}
    tree['cases'].update({g:y for g,x in checked['cases'].items() if (y:=walk(x)) is not None})
    return tree


def standard(path):
    sys.path.insert(0,str(HERE.parent/'Round7'))
    from AutoAbsence import derive_absences,verify as standard_verify
    packet=read(path)
    def walk(rows,node,inherited=BASE):
        bans,local=derive(rows,inherited)
        assert not local['reason'] and set(bans[1:])<=derive_absences(rows).keys()
        extra=sorted(set(bans)-set(inherited))
        if 'pivot' in node:
            q=node['pivot']; kids,_=child_domain(rows,bans,q)
            out={'pivot':q,'cases':{h:walk(kids[h],c,bans) for h,c in node['cases'].items()}}
            return {**out,'absent':extra} if extra else out
        return {'forest':node,'absent':extra} if extra else node
    ds,_=child_domain(FIRST,BASE,P)
    root={'pivot':P,'cases':{g:walk(ds[g],node) for g,node in packet['cases'].items()}}
    # The canonical second split pivot is certified in the inherited root packet.
    book=read(HERE.parents[1]/'Dec04Frontier2400/Root724/Forest74.json')['ecpp']
    ecpp={**packet['ecpp'],str(P):book[str(P)]}
    target=HERE/'AssistTwoStandard.json'
    pending=HERE/'AssistTwoStandardPending.json'
    store(pending,{'key':[7,24],'first':2,'proof':root,'ecpp':ecpp})
    receipt=standard_verify(pending)
    pending.replace(target)
    store(HERE/'AssistTwoStandardReceipt.json',receipt)
    print('standard',receipt['sha256'],'strict paths',len(receipt['strict_leaf_paths']),flush=True)


def factor_probe(a):
    from math import gcd
    from subprocess import TimeoutExpired
    from sympy import isprime
    trial=read(TRIAL); _,ds,_=inventory()
    known=read(HERE/'AssistTwoFactors.json')
    ecm_root='/home/storm/opt/p19-tools/usr'
    jobs=[]
    for g in a.g:
        rows=ds[str(g)]; b,_=derive(rows); st=C.State(rows,absent=b[1:])
        forest=trial['direct'][str(g)]['forest']
        _,f,mark=score(st,forest,True)
        terms=[(p,e,C.sigma(p,e)) for p,e in rows]
        terms.extend(sorted((w for w in f.witness(mark) if w[2]>1),key=lambda w:-w[2])[:a.max_children])
        for p,e,c in terms:
            for q in [2,*known.get(f'{p},{e}',[])]:
                while c%q==0: c//=q
            if c>1 and not isprime(c): jobs.append((p,e,c))

    def probe(job):
        p,e,c=job
        try:
            cp=run(['wsl','-d','Ubuntu','--','timeout',str(max(1,int(a.seconds))),'env',
                    f'LD_LIBRARY_PATH={ecm_root}/lib/x86_64-linux-gnu',f'{ecm_root}/bin/ecm','-q','-c','28','8500'],
                   input=f'{c}\n',capture_output=True,text=True,timeout=a.seconds+4)
            words=cp.stdout.split()
        except TimeoutExpired:
            words=[]
        n=C.sigma(p,e)
        hits={int(s) for s in words if s.isdecimal() and 2<int(s)<c and gcd(n,int(s))==int(s) and isprime(int(s))}
        print('ecm',p,e,c.bit_length(),sorted(hits),flush=True)
        return p,e,hits

    hints={}
    with ThreadPoolExecutor(max_workers=a.workers) as pool:
        for p,e,hits in pool.map(probe,list(dict.fromkeys(jobs))):
            if hits: hints[f'{p},{e}']=sorted(hits|set(hints.get(f'{p},{e}',[])))
    store(HERE/'AssistTwoECM.json',hints)


def search(a):
    init=read(R6/'LowTwoTrial.json'); _,ds,_=inventory()
    cfg=argparse.Namespace(tag='Unused', donors=False,no_bank=False,resume=False,preserve=True,
                           edges=1100,head=72,lookahead=4,witness_bits=2600,prime_bits=1650,
                           bits=1600,limit=11000,witnesses=1600,rounds=100)
    cfg.factor_source=sorted(R3.glob('SevenFactors*.json'))+[R3/'SevenSharedFactors.json',R6/'LowTwoFactors.json']
    factorpath=HERE/'AssistTwoFactors.json'
    if factorpath.exists():cfg.factor_source.append(factorpath)
    ecm=HERE/'AssistTwoECM.json'
    if ecm.exists():cfg.factor_source.append(ecm)
    trial=Trial(cfg)
    out=read(TRIAL) if TRIAL.exists() else {'direct':{},'nested':{}}
    for g in sorted(set(a.g)):
        rows=ds[str(g)]; b,_=derive(rows)
        prior=out['direct'].get(str(g),init['direct'][str(g)])['forest']
        if a.mode=='direct':
            rec=grow(trial,rows,b,prior,a.seconds)
            out['direct'][str(g)]=rec
            print(g,{k:v for k,v in rec.items() if k!='forest'},flush=True)
            store(TRIAL,out); store(factorpath,trial.factbook)
        else:
            st=C.State(rows,absent=b[1:]); roots,_=trial.seed(rows,st,prior,True)
            axes=select(trial,rows,b,roots,7)
            if not axes: continue
            n,qq,kids,tail=axes[0]; q=-qq
            prev=out['nested'].setdefault(str(g),{'pivot':q,'cases':{}})
            if prev['pivot']!=q: continue
            old=init['nested'].get(str(g),{})
            scan=sorted(kids,key=lambda h:(int(h) not in (2,4),int(h)))
            selected=0
            for h in scan:
                initial=old.get('cases',{}).get(h) if old.get('pivot')==q else None
                case=prev['cases'].get(h,initial)
                bb,loc=derive(kids[h],b)
                if loc['reason'] or case and case['strict_hint']: continue
                rec=grow(trial,kids[h],bb,case['forest'] if case else prior,a.seconds)
                prev['cases'][h]=rec
                print(g,h,n,tail,{k:v for k,v in rec.items() if k!='forest'},flush=True)
                store(TRIAL,out); store(factorpath,trial.factbook)
                selected+=1
                if selected>=a.max_children: break


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode',choices=['pack','standard','direct','nested','ecm'])
    ap.add_argument('--g',type=int,nargs='+',choices=RESIDUAL,default=[4])
    ap.add_argument('--seconds',type=float,default=15)
    ap.add_argument('--max-children',type=int,default=10)
    ap.add_argument('--workers',type=int,default=3)
    args=ap.parse_args()
    if args.mode=='pack': pack(args.g,args.workers)
    elif args.mode=='standard': standard(PACKET)
    elif args.mode=='ecm': factor_probe(args)
    else: search(args)
