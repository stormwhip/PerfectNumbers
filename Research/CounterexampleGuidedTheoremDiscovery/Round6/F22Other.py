"""Bounded exact forests/ECM for f22:g1:h=6,10,12 only."""
import argparse
import json
from math import gcd
from pathlib import Path
from subprocess import run,TimeoutExpired
import sys
from time import perf_counter

HERE=Path(__file__).resolve().parent
R3=HERE.parent/'Round3'; R4=HERE.parent/'Round4'; R5=HERE.parent/'Round5'
sys.path[:0]=[str(R5),str(R4),str(R3)]
from F22Improve import config,exchange,assess
from MidSeven import setup,GP
from SevenSearch import B,C,Trial,child_domain,read,store
from SevenPack import compact
from SevenReplay import verify
from sympy import divisors,isprime

TARGET=('6','10','12')
ROOT='/home/storm/opt/p19-tools/usr'


def ecm(z,e,r,budget,curves=24,b1=6500):
    try:
        cp=run(['wsl','-d','Ubuntu','--','timeout',str(budget),'env',f'LD_LIBRARY_PATH={ROOT}/lib/x86_64-linux-gnu',f'{ROOT}/bin/ecm','-q','-c',str(curves),str(b1)],input=f'{r}\n',capture_output=True,text=True,timeout=budget+3)
    except TimeoutExpired:
        return set()
    return {int(p) for p in cp.stdout.split() if p.isdecimal() and 2<int(p)<r and r%int(p)==0 and C.sigma(z,e)%int(p)==0 and isprime(int(p))}


def factors(z,e,c):
    parts={1:z-1}
    for d in divisors(e+1)[1:]:
        n=z**d-1
        for h,m in parts.items():
            if d%h==0:n//=m
        parts[d]=n
        m=gcd(n,c)
        if m>1 and not isprime(m):yield m


def main():
    sys.set_int_max_str_digits(0)
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode',choices=('profile','grow','split','pack','supplement'))
    ap.add_argument('--only',type=int,nargs='+')
    ap.add_argument('--target',choices=TARGET)
    ap.add_argument('--seconds',type=float,default=65)
    ap.add_argument('--cases',type=int,default=8)
    args=ap.parse_args(); t=perf_counter()
    source,_,p,parent,ds,tail=setup()
    r4=read(R4/'MidSevenTrial.json')
    z=r4['pivot']
    if args.mode not in ('pack','supplement'):
        h=args.target
        if h not in TARGET:ap.error('one exact residual is required')
        rows=ds[h]; st=C.State(rows)
        a=config(source,args.seconds,h)
        a.factor_source.extend([R4/'MidSevenFactors.json']+[f for f in R5.glob('F22*Factors.json')])
        book=HERE/f'F22Other{h}Factors.json'
        if book.exists():a.factor_source.append(book)
        trial=Trial(a)
        dest=HERE/f'F22Other{h}Trial.json'; prior=read(dest) if dest.exists() else r4['screen'][h]
        old=prior['forest']; v0,w=assess(st,old,True)
        if args.mode=='profile':
            jobs=[]; d=st.D
            for q in old['roots']:
                while d%q==0:d//=q
            for q,e in rows:
                jobs.extend((q,e,r,True) for r in factors(q,e,d))
            jobs.extend((q,e,r,False) for q,e,c in sorted(w,key=lambda w:-w[2]) if c>1 for r in factors(q,e,c))
            roots=set(old['roots']); hints={}; results=[]
            for q,e,r,compulsory in list(dict.fromkeys(jobs))[:args.cases]:
                f=ecm(q,e,r,6)
                results.append([q,e,r.bit_length(),compulsory,sorted(f)])
                if f:
                    hints.setdefault(f'{q},{e}',set()).update(f)
                    roots.update(k for k in f if st.D%k==0 and k not in st.rows and k not in st.bad)
                print(h,q,e,r.bit_length(),compulsory,sorted(f),flush=True)
            axes=[]
            for q in sorted(roots,reverse=True)[:6]:
                sub,tail4=child_domain(rows,(19,),q)
                axes.append({'pivot':q,'domain':list(map(int,sub)),'tail':tail4})
            axes.sort(key=lambda x:(len(x['domain']),-x['pivot']))
            store(book,{k:sorted(v|set(trial.factbook.get(k,()))) for k,v in hints.items()})
            store(HERE/f'F22Other{h}Profile.json',{'h':int(h),'rows':rows,'floor':len(str(v0))-1,'ecm':results,'axes':axes,'seconds':round(perf_counter()-t,3)})
            print(h,'axes',[(a['pivot'],len(a['domain'])) for a in axes],'wall',round(perf_counter()-t,3),flush=True)
        elif args.mode=='split':
            axis=min(read(HERE/'F22OtherCompulsory.json')[h]['ecm_axes'],key=lambda a:len(a['domain']))
            q=axis['pivot']; assert st.D%q==0 and trial.primehint(q)
            zz,zt=child_domain(rows,(19,),q); assert axis['domain']==list(map(int,zz)) and axis['tail']==zt
            sub=HERE/f'F22Other{h}Split.json'; info=read(sub) if sub.exists() else {**axis,'cases':{}}
            a.head=96
            for k,rr in zz.items():
                if args.only and int(k) not in args.only:continue
                oldrec=info['cases'].get(k,{})
                if oldrec.get('strict_hint'):continue
                rec=trial.search(rr,oldrec.get('forest',old)); info['cases'][k]=rec
                store(sub,info)
                print(h,k,rec['best_floor'],rec['strict_hint'],rec['seconds'],flush=True)
            print(h,'split wall',round(perf_counter()-t,3),flush=True)
        else:
            if v0>B:return
            best,v=old,v0; log=[]
            for head in (64,96,160):
                f={**old,'head':head}; b,_=assess(st,f);log.append(['head',head,len(str(b))-1,b>B])
                if b>v:best,v=f,b
            best,v,count=exchange(st,best,trial,perf_counter()+args.seconds/4)
            log.append(['exchange',count,len(str(v))-1,v>B]); print(h,log,flush=True)
            if v<=B:
                a.head=best['head']; out=trial.search(rows,best); b,_=assess(st,out['forest'])
                log.append(['growth',out['seconds'],len(str(b))-1,b>B]);
                if b>v:best,v=out['forest'],b
            C.validate_forest(st,best['roots'],best['owners'],best['head'],trial.primehint)
            store(dest,{'h':int(h),'rows':rows,'forest':best,'floor':len(str(v))-1,'strict':v>B,'log':log,'seconds':round(perf_counter()-t,3)})
            print(h,log,'wall',round(perf_counter()-t,3),flush=True)
    else:
        cases={};want={p,z};have={}
        for h in TARGET:
            d=HERE/f'F22Other{h}Trial.json'
            if not d.exists():continue
            r=read(d)
            if r['strict']:
                f=compact(ds[h],r['forest'],128); cases[h]=f
                want.update(q for q in f['roots']+[q for q,z0 in f['owners']] if q>=2**64)
        if args.mode=='supplement':
            cases={}; want={p,z}
            for h in TARGET:
                sp=HERE/f'F22Other{h}Split.json'
                if not sp.exists():continue
                info=read(sp); q=info['pivot']; sub,qt=child_domain(ds[h],(19,),q)
                assert list(map(int,sub))==info['domain'] and qt==info['tail']
                leaves={}
                for k,r in info['cases'].items():
                    if r['strict_hint']:
                        leaves[k]=compact(sub[k],r['forest'],128)
                        print('compacted',h,k,'wall',round(perf_counter()-t,3),flush=True)
                if leaves:
                    if q>=2**64:want.add(q)
                    cases[h]={'pivot':q,'cases':leaves}
                    for f in leaves.values():want.update(q for q in f['roots']+[q for q,z0 in f['owners']] if q>=2**64)
        if not cases:
            print('no strict candidates');return
        for path in list(R3.glob('SevenF*.json'))+[R4/'MidSevenNestedPacket.json',R5/'F22Packet.json',HERE/'F22OtherPacket.json']:
            if path.exists() and (path.parent!=R3 or path.stem.removeprefix('SevenF').isdigit()):
                have.update({q:c for q,c in read(path)['ecpp'].items() if int(q) in want})
        missing=sorted(want-set(map(int,have)))
        for i in range(0,len(missing),12):
            batch=missing[i:i+12]
            cp=run(['wsl','-d','Ubuntu','--',GP,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in batch),capture_output=True,text=True,timeout=120,check=True)
            chains=[json.loads(line) for line in cp.stdout.splitlines() if line.startswith('[')]
            assert [c[0][0] for c in chains]==batch
            have.update({str(c[0][0]):c for c in chains})
        name='F22OtherSplit' if args.mode=='supplement' else 'F22Other'
        dest=HERE/f'{name}Pending.json'
        store(dest,{'key':[7,24],'first':22,'proof':{'pivot':p,'cases':{'1':{'pivot':z,'cases':cases}}},'ecpp':have})
        r=verify(dest); dest.replace(HERE/f'{name}Packet.json'); store(HERE/f'{name}Receipt.json',r)
        print('heights represented',list(cases),'strict leaves',len(r['strict_leaf_paths']),'wall',round(perf_counter()-t,3),flush=True)


if __name__=='__main__':main()
