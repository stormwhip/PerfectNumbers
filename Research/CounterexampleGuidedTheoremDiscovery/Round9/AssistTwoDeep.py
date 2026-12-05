"""Bounded f2:g16/g28 only; exact LowTwo absence rules and independent cold verification."""
import argparse
from math import gcd
from pathlib import Path
from subprocess import run
import json
import sys
from time import perf_counter

HERE=Path(__file__).resolve().parent; R=HERE.parent
sys.path.insert(0,str(R/'Round6'))
from F22Other import ecm,factors,isprime
from LowTwo import B,C,P,FIRST,BASE,derive,child_domain,verify
from LowTwoSearch import grow,score,compact,Trial,read,store,GP

TARGET=('16','28')

def main():
    sys.set_int_max_str_digits(0)
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('mode',choices=('profile','direct','split','deep','pack','supplement'));ap.add_argument('--g',choices=TARGET);ap.add_argument('--seconds',type=float,default=30);ap.add_argument('--only',nargs='+',type=int);ap.add_argument('--h',choices=('1','2','4','6','10','12'))
    a=ap.parse_args(); t=perf_counter(); ds,_=child_domain(FIRST,BASE,P); old=read(R/'Round6'/'LowTwoTrial.json')
    if a.mode not in ('pack','supplement'):
        g=a.g; assert g in TARGET; rr=ds[g]; bans,local=derive(rr); assert not local['reason']; st=C.State(rr,absent=bans[1:]); prior=old['direct'][g]['forest']; label=set(prior['roots']); bank=HERE/f'AssistTwoDeep{g}Factor.json'; profile=HERE/f'AssistTwoDeep{g}Profile.json'
        cfg=argparse.Namespace(**read(R/'Round3'/'SevenTrialF2.json')['config']); cfg.factor_source=[R/'Round3'/'SevenSharedFactors.json',R/'Round6'/'LowTwoFactors.json']; cfg.resume=False;cfg.preserve=True;cfg.head=96;cfg.limit=12000;cfg.bits=1700;cfg.rounds=110;cfg.witnesses=800
        if bank.exists():cfg.factor_source.append(bank)
        tr=Trial(cfg)
        if a.mode=='profile':
            res=st.D; out=[]; fb={}
            for q in label:
                while res%q==0:res//=q
            for q,e in rr:
                d=gcd(res,C.sigma(q,e)); ff={d} if d>1 and isprime(d) else set()
                for n in factors(q,e,d):
                    tt=perf_counter(); w=ecm(q,e,n,48,160,90000);out.append([q,e,n.bit_length(),sorted(w),round(perf_counter()-tt,3)]);print(g,out[-1],flush=True);ff.update(w)
                if ff:fb[f'{q},{e}']=sorted(ff);label.update(ff)
            axes=[]
            for q in sorted(label,reverse=True)[:7]:
                assert st.D%q==0
                zz,tail=child_domain(rr,bans,q);axes.append({'pivot':q,'domain':list(map(int,zz)),'tail':tail})
            axes.sort(key=lambda v:len(v['domain']));store(profile,{'g':int(g),'bans':bans,'axes':axes,'attempts':out,'seconds':round(perf_counter()-t,3)});store(bank,fb);print(g,axes[:2],flush=True)
        elif a.mode=='direct':
            path=HERE/f'AssistTwoDeep{g}Direct.json'; previous=read(path)['forest'] if path.exists() else prior
            v=grow(tr,rr,bans,previous,a.seconds);store(path,v);print(g,'direct',v['floor'],v['strict_hint'],v['seconds'],flush=True)
        elif a.mode=='deep':
            assert g=='16' and a.h
            h=a.h; d=read(HERE/'AssistTwoDeep16Split.json'); zz,_=child_domain(rr,bans,d['pivot']); r=zz[h]; bb,l=derive(r,bans); assert not l['reason']
            _,q,expected,tail=read(HERE/'AssistTwoDeep16WeakAxes.json')[h]['axes'][0]; subset,tt=child_domain(r,bb,q);assert tt==tail and expected==list(map(int,subset))
            path=HERE/f'AssistTwoDeep16H{h}Split.json'; out=read(path) if path.exists() else {'pivot':q,'domain':expected,'tail':tt,'cases':{}}
            if len(subset)>18 and not a.only:raise ValueError('wide exact domain')
            for k,v in subset.items():
                if a.only and int(k) not in a.only:continue
                b,l=derive(v,bb); old0=out['cases'].get(k,{})
                if l['reason'] or old0.get('strict_hint'):continue
                a0=grow(tr,v,b,old0.get('forest',d['cases'][h]['forest']),a.seconds);out['cases'][k]=a0;store(path,out);print(g,h,k,a0['floor'],a0['strict_hint'],a0['seconds'],flush=True)
            print(g,h,'wall',round(perf_counter()-t,3),flush=True)
        else:
            d=read(profile)['axes'][0]; q=d['pivot']; zz,tn=child_domain(rr,bans,q); assert tn==d['tail'] and d['domain']==list(map(int,zz));
            path=HERE/f'AssistTwoDeep{g}Split.json'; out=read(path) if path.exists() else {**d,'cases':{}}
            if len(zz)>18 and not a.only: raise ValueError('wide axis requires explicit probe subset')
            for h,rrr in zz.items():
                if a.only and int(h) not in a.only:continue
                bb,loc=derive(rrr,bans); oldr=out['cases'].get(h,{})
                if loc['reason'] or oldr.get('strict_hint'):continue
                v=grow(tr,rrr,bb,oldr.get('forest',prior),a.seconds);out['cases'][h]=v;store(path,out);print(g,h,v['floor'],v['strict_hint'],v['seconds'],flush=True)
            print(g,'wall',round(perf_counter()-t,3),flush=True)
    else:
        cases={}; have={}; want=set()
        for g in TARGET:
            if a.mode=='supplement':
                if g!='16':continue
                base=read(HERE/'AssistTwoDeep16Split.json'); pivot=base['pivot']; rr=ds[g]; bb,_=derive(rr); sub,_=child_domain(rr,bb,pivot); nodes={}
                for path in sorted(HERE.glob('AssistTwoDeep16H*Split.json')):
                    h=path.stem.removeprefix('AssistTwoDeep16H').removesuffix('Split'); d=read(path); q=d['pivot']; ban,l=derive(sub[h],bb); assert not l['reason']; kids,t0=child_domain(sub[h],ban,q); assert list(map(int,kids))==d['domain'] and t0==d['tail']; leaves={}
                    for k,rec in d['cases'].items():
                        if rec['strict_hint']:
                            b3,loc=derive(kids[k],ban); assert not loc['reason']; f=compact(kids[k],b3,rec['forest'],128);leaves[k]=f
                            want.update(pr for pr in f['roots']+[pr for pr,_ in f['owners']] if pr>=2**64)
                    if leaves:
                        nodes[h]={'pivot':q,'cases':leaves}
                        if q>=2**64:want.add(q)
                if nodes:
                    cases[g]={'pivot':pivot,'cases':nodes}
                    if pivot>=2**64:want.add(pivot)
                continue
            direct=HERE/f'AssistTwoDeep{g}Direct.json'
            if direct.exists() and (r:=read(direct))['strict_hint']:
                ban,local=derive(ds[g]); assert not local['reason']; f=compact(ds[g],ban,r['forest'],128); cases[g]=f
                want.update(q for q in f['roots']+[q for q,k in f['owners']] if q>=2**64)
                continue
            path=HERE/f'AssistTwoDeep{g}Split.json'
            if not path.exists():continue
            rr=ds[g]; bb,_=derive(rr); z=read(path); pivot=z['pivot']; sub,bt=child_domain(rr,bb,pivot); assert bt==z['tail']; leaves={}
            for h,rec in z['cases'].items():
                if rec['strict_hint']:
                    b3,loc=derive(sub[h],bb); assert not loc['reason']; f=compact(sub[h],b3,rec['forest'],128); leaves[h]=f
                    want.update(q for q in f['roots']+[q for q,k in f['owners']] if q>=2**64)
            if leaves:
                cases[g]={'pivot':pivot,'cases':leaves}
                if pivot>=2**64:want.add(pivot)
        if not cases: print('no strict subset');return
        for folder in ('Round3','Round4','Round5','Round6','Round9'):
            for p in (R/folder).glob('*Packet.json'):
                have.update({q:c for q,c in read(p).get('ecpp',{}).items() if int(q) in want})
        miss=sorted(want-set(map(int,have)))
        for i in range(0,len(miss),12):
            chunk=miss[i:i+12]; cp=run(['wsl','-d','Ubuntu','--',GP,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in chunk),capture_output=True,text=True,timeout=120,check=True)
            chains=[json.loads(line) for line in cp.stdout.splitlines() if line.startswith('[')];assert [c[0][0] for c in chains]==chunk;have.update({str(c[0][0]):c for c in chains})
        tag='Supplement' if a.mode=='supplement' else ''
        p=HERE/f'AssistTwoDeep{tag}Pending.json'; store(p,{'key':[7,24],'first':2,'cases':cases,'ecpp':have}); r=verify(p); p.replace(HERE/f'AssistTwoDeep{tag}Packet.json');store(HERE/f'AssistTwoDeep{tag}Receipt.json',r)
        print('whole seconds',r['new_closed'],'wall',round(perf_counter()-t,3),flush=True)

if __name__=='__main__':main()
