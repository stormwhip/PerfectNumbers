"""Bounded assisted LowTwo g16 residual targets only, independent cold proof packet."""
import argparse
from math import gcd
from pathlib import Path
from subprocess import run
import json
import sys
from time import perf_counter
HERE=Path(__file__).resolve().parent; R=HERE.parent
sys.path.insert(0,str(R/'Round9'))
from AssistTwoDeep import C,B,BASE,FIRST,P,derive,child_domain,verify,Trial,grow,score,compact,read,store,GP,factors,ecm,isprime
T=('6','10','12','4K2')

def inputs():
    ds,_=child_domain(FIRST,BASE,P); pp=ds['16']; ban,_=derive(pp); top=read(R/'Round9'/'AssistTwoDeep16Split.json'); d,tail=child_domain(pp,ban,top['pivot']); assert list(map(int,d))==top['domain'] and tail==top['tail']; four=read(R/'Round9'/'AssistTwoDeep16H4Split.json'); b4,_=derive(d['4'],ban); s4,t4=child_domain(d['4'],b4,four['pivot']); assert list(map(int,s4))==four['domain'] and t4==four['tail']; out={h:(d[h],ban,top['cases'][h]['forest']) for h in T[:3]};out['4K2']=(s4['2'],b4,four['cases']['2']['forest']);return pp,top['pivot'],four['pivot'],out

def main():
    sys.set_int_max_str_digits(0); ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('mode',choices=('profile','direct','split','pack','supplement'));ap.add_argument('--target',choices=T);ap.add_argument('--seconds',type=float,default=45);ap.add_argument('--only',type=int,nargs='+');ap.add_argument('--pivot',type=int);ap.add_argument('--b1',type=int,default=85000);ap.add_argument('--curves',type=int,default=100);a=ap.parse_args(); tick=perf_counter(); pp,top,x4,ctx=inputs()
    if a.mode not in ('pack','supplement'):
        h=a.target; assert h in T; rr,inner,prior=ctx[h]; bans,local=derive(rr,inner); assert not local['reason']; st=C.State(rr,absent=bans[1:]); stem=HERE/f'TwoSixteen{h}'; bank=HERE/f'{stem.name}Factors.json'; prof=HERE/f'{stem.name}Profile.json'; path=HERE/f'{stem.name}Direct.json'; old=read(path)['forest'] if path.exists() else prior
        cfg=argparse.Namespace(**read(R/'Round3'/'SevenTrialF2.json')['config']);cfg.factor_source=[R/'Round3'/'SevenSharedFactors.json',R/'Round6'/'LowTwoFactors.json'];cfg.resume=False;cfg.preserve=True;cfg.head=96;cfg.limit=12500;cfg.bits=1750;cfg.rounds=120;cfg.witnesses=1050;cfg.lookahead=4
        if bank.exists():cfg.factor_source.append(bank)
        tr=Trial(cfg)
        if a.mode=='profile':
            known=set(old['roots']); n=st.D; hints={}; report=[]
            for q in known:
                while n%q==0:n//=q
            v,ff,m=score(st,old,True); w=sorted(ff.witness(m),key=lambda a:-a[2]); tasks=[]
            for q,e in rr:
                d=gcd(n,C.sigma(q,e)); tasks.extend((True,q,e,r) for r in factors(q,e,d));
                if d>1 and isprime(d):hints.setdefault(f'{q},{e}',[]).append(d); known.add(d)
            for q,e,c in w[:5]:tasks.extend((False,q,e,r) for r in factors(q,e,c))
            for mandatory,q,e,r in list(dict.fromkeys(tasks))[:9]:
                t=perf_counter(); f=ecm(q,e,r,a.seconds if mandatory else 6,a.curves if mandatory else 32,a.b1 if mandatory else 18000); report.append([mandatory,q,e,r.bit_length(),sorted(f),round(perf_counter()-t,3)]); print(h,report[-1],flush=True)
                if f:hints.setdefault(f'{q},{e}',[]).extend(sorted(f));known.update(p for p in f if st.D%p==0 and p not in st.rows)
            axes=[]
            for q in sorted(known,reverse=True)[:7]:
                kids,tail=child_domain(rr,bans,q);axes.append({'pivot':q,'domain':list(map(int,kids)),'tail':tail})
            axes.sort(key=lambda v:len(v['domain']));store(prof,{'h':h,'rows':rr,'bans':bans,'axes':axes,'probes':report,'prior_floor':len(str(v))-1,'seconds':round(perf_counter()-tick,3)});store(bank,{k:sorted(set(v))for k,v in hints.items()});print(h,[(len(a['domain']),a['pivot'])for a in axes],flush=True)
        elif a.mode=='direct':
            r=grow(tr,rr,bans,old,a.seconds);store(path,r);print(h,'direct',r['floor'],r['strict_hint'],r['seconds'],flush=True)
        else:
            q=a.pivot or read(prof)['axes'][0]['pivot']; assert st.D%q==0 and tr.primehint(q); kids,tail=child_domain(rr,bans,q); dest=HERE/f'{stem.name}Split.json'; r=read(dest) if dest.exists() else {'pivot':q,'domain':list(map(int,kids)),'tail':tail,'cases':{}}
            assert r['pivot']==q and r['domain']==list(map(int,kids)) and r['tail']==tail
            if len(kids)>22 and not a.only: raise ValueError('need capped explicit children')
            for k,ss in kids.items():
                if a.only and int(k) not in a.only:continue
                bb,n=derive(ss,bans); prev=r['cases'].get(k,{})
                if n['reason'] or prev.get('strict_hint'):continue
                u=grow(tr,ss,bb,prev.get('forest',old),a.seconds);r['cases'][k]=u;store(dest,r);print(h,k,u['floor'],u['strict_hint'],u['seconds'],flush=True)
    else:
        cases={};want={top};have={}
        def leaf(rows,bb,r):
            f=compact(rows,bb,r['forest'],128);want.update(q for q in f['roots']+[q for q,w in f['owners']] if q>=2**64);return f
        for h,(rr,bb,prior) in ctx.items():
            if a.mode=='supplement' and h not in ('6','10'):continue
            ban,loc=derive(rr,bb); assert not loc['reason']; path=HERE/f'TwoSixteen{h}Direct.json'; node=None
            if path.exists() and (a0:=read(path))['strict_hint']:node=leaf(rr,ban,a0)
            else:
                pp0=HERE/f'TwoSixteen{h}Split.json'
                if pp0.exists():
                    d=read(pp0); y=d['pivot']; zz,tail=child_domain(rr,ban,y); assert list(map(int,zz))==d['domain'] and tail==d['tail']; strict={}
                    for k,r in d['cases'].items():
                        if r['strict_hint']:
                            b,l=derive(zz[k],ban);assert not l['reason'];strict[k]=leaf(zz[k],b,r)
                    if strict:
                        node={'pivot':y,'cases':strict}
                        if y>=2**64:want.add(y)
            if node:
                if h=='4K2':cases['4']={'pivot':x4,'cases':{'2':node}};want.add(x4)
                else:cases[h]=node
        if not cases:print('no strict candidates');return
        for rd in ('Round4','Round5','Round6','Round9','Round10'):
            for path in (R/rd).glob('*Packet.json'):
                have.update({q:c for q,c in read(path).get('ecpp',{}).items() if int(q) in want})
        missing=sorted(want-set(map(int,have))); print('mint',len(missing),flush=True)
        for i in range(0,len(missing),12):
            chunk=missing[i:i+12]; cp=run(['wsl','-d','Ubuntu','--',GP,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in chunk),capture_output=True,text=True,timeout=120,check=True)
            chains=[json.loads(l) for l in cp.stdout.splitlines() if l.startswith('[')]; assert [c[0][0] for c in chains]==chunk;have.update({str(c[0][0]):c for c in chains})
        name='TwoSixteenSupplement' if a.mode=='supplement' else 'TwoSixteen'
        dest=HERE/f'{name}Pending.json';store(dest,{'key':[7,24],'first':2,'cases':{'16':{'pivot':top,'cases':cases}},'ecpp':have}); u=verify(dest);dest.replace(HERE/f'{name}Packet.json');store(HERE/f'{name}Receipt.json',u);print('cases',list(cases),'wall',round(perf_counter()-tick,3),flush=True)
if __name__=='__main__':main()
