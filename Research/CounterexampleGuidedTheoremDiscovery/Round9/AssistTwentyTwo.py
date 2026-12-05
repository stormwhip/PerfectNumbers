"""Assisted f22 remaining constrained paths; compulsory cyclotomic ECM and exact narrow split."""
import argparse
import json
from math import gcd
from pathlib import Path
from subprocess import run
import sys
from time import perf_counter

HERE=Path(__file__).resolve().parent
R=HERE.parent
sys.path.insert(0,str(R/'Round6'))
from F22Other import ecm,factors,setup,config,Trial,C,GP,B,assess,child_domain,read,store,verify,compact,isprime

TARGET=('H2','H10K2')

def ctx():
    src,_,p,_,ds,_=setup(); rt=read(R/'Round4'/'MidSevenTrial.json'); zz=rt['pivot']
    old=read(R/'Round5'/'F222Trial.json')['forest']; old10=read(R/'Round6'/'F22Other10Split.json'); y=old10['pivot']
    return src,p,zz,y,{'H2':(ds['2'],old),'H10K2':(child_domain(ds['10'],(19,),y)[0]['2'],old10['cases']['2']['forest'])}


def main():
    sys.set_int_max_str_digits(0)
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode',choices=('profile','grow','split','pack','supplement'))
    ap.add_argument('--target',choices=TARGET)
    ap.add_argument('--seconds',type=float,default=35)
    ap.add_argument('--b1',type=int,default=65000)
    ap.add_argument('--curves',type=int,default=128)
    ap.add_argument('--pivot',type=int)
    ap.add_argument('--only',nargs='+',type=int)
    ap.add_argument('--tag',default='')
    ap.add_argument('--under',choices=('4','6'))
    a=ap.parse_args(); t=perf_counter(); src,p,z,y,targets=ctx()
    if a.mode not in ('pack','supplement'):
        if not a.target:ap.error('need exact target')
        name=a.target; rr,prior=targets[name]; st=C.State(rr)
        base=HERE/f'AssistTwentyTwo{name}'
        pr_path=base.with_name(base.name+'Profile.json'); bank=base.with_name(base.name+'Factors.json')
        config0=config(src,a.seconds,name); config0.head=96; config0.witnesses=1300; config0.rounds=150;config0.lookahead=4
        config0.factor_source.extend(sorted((R/'Round6').glob('F22Other*Factors.json')))
        extra=R/'Round6'/'F22OtherFinalWitness.json'
        if extra.exists() and name=='H10K2':
            extra_links=read(extra)['new']; tmp=HERE/'AssistTwentyTwoRound6Witness.json';store(tmp,extra_links);config0.factor_source.append(tmp)
        if bank.exists(): config0.factor_source.append(bank)
        if a.under:
            assert name=='H2' and a.mode=='split'
            parent=read(HERE/'AssistTwentyTwoH2SplitA.json')
            rr=child_domain(rr,(19,),parent['pivot'])[0][a.under]; st=C.State(rr)
            prior=parent['cases'][a.under]['forest']; base=base.with_name(base.name+'Under'+a.under)
        trial=Trial(config0)
        if a.mode=='profile':
            d=st.D; root=set(prior['roots']); labels={}; results=[]
            for q in root:
                while d%q==0:d//=q
            for q,e in rr:
                for r in factors(q,e,d):
                    tick=perf_counter(); f=ecm(q,e,r,a.seconds,a.curves,a.b1)
                    results.append([q,e,r.bit_length(),sorted(f),round(perf_counter()-tick,3)]); print(name,results[-1],flush=True)
                    for v in f:
                        assert d%v==0 and st.D%v==0
                        labels.setdefault(f'{q},{e}',set()).add(v);root.add(v)
            axes=[]
            for q in sorted(root,reverse=True)[:10]:
                child,tail=child_domain(rr,(19,),q);axes.append({'pivot':q,'domain':list(map(int,child)),'tail':tail})
            axes.sort(key=lambda a:(len(a['domain']),-a['pivot']))
            store(pr_path,{'rows':rr,'results':results,'axes':axes,'seconds':round(perf_counter()-t,3)})
            store(bank,{k:sorted(v) for k,v in labels.items()});print(name,axes[:3],flush=True)
        elif a.mode=='grow':
            dest=base.with_name(base.name+'Direct'+a.tag+'.json')
            old=read(dest) if dest.exists() else {}
            r=trial.search(rr,old.get('forest',prior));store(dest,r); print(name,r['best_floor'],r['strict_hint'],r['seconds'],flush=True)
        else:
            q=a.pivot or read(pr_path)['axes'][0]['pivot']; assert trial.primehint(q) and st.D%q==0
            child,tail=child_domain(rr,(19,),q); part=base.with_name(base.name+'Split'+a.tag+'.json'); obj=read(part) if part.exists() else {'pivot':q,'domain':list(map(int,child)),'tail':tail,'cases':{}}
            assert obj['domain']==list(map(int,child)) and obj['tail']==tail and obj['pivot']==q
            for k,v in child.items():
                if a.only and int(k) not in a.only:continue
                old=obj['cases'].get(k,{})
                if old.get('strict_hint'):continue
                u=trial.search(v,old.get('forest',prior)); obj['cases'][k]=u;store(part,obj); print(name,k,u['best_floor'],u['strict_hint'],u['seconds'],flush=True)
    else:
        want={p,z}; cases={}; labs={}
        def mk(rr,v):
            f=compact(rr,v['forest'],128); want.update(x for x in f['roots']+[x for x,q in f['owners']] if x>=2**64); return f
        for name,(rr,_) in targets.items():
            if a.mode=='supplement':
                if name!='H2':continue
                root=read(HERE/'AssistTwentyTwoH2SplitA.json'); q=root['pivot']; sub,_=child_domain(rr,(19,),q)
                node={'pivot':q,'cases':{}}; want.add(q)
                d4=HERE/'AssistTwentyTwoH2Under4Direct.json'
                if d4.exists() and (v:=read(d4))['strict_hint']:
                    node['cases']['4']=mk(sub['4'],v)
                    print('compacted h2:k4',round(perf_counter()-t,3),flush=True)
                b=read(HERE/'AssistTwentyTwoH2Under6SplitB.json'); w=b['pivot']; cc,ct=child_domain(sub['6'],(19,),w)
                assert b['domain']==list(map(int,cc)) and b['tail']==ct
                bc={j:mk(cc[j],v) for j,v in b['cases'].items() if v['strict_hint']}
                if bc:
                    want.add(w); node['cases']['6']={'pivot':w,'cases':bc}
                if node['cases']:cases['2']=node
                continue
            direct=sorted(HERE.glob(f'AssistTwentyTwo{name}Direct*.json'))
            splits=sorted(HERE.glob(f'AssistTwentyTwo{name}Split*.json'))
            node=None
            strict=[v for path in direct if (v:=read(path))['strict_hint']]
            if strict:node=mk(rr,strict[-1])
            elif splits:
                full=[]
                for path in splits:
                    obj=read(path); sub,tail=child_domain(rr,(19,),obj['pivot']); assert tail==obj['tail'] and list(map(int,sub))==obj['domain']
                    ok={k:v for k,v in obj['cases'].items() if v['strict_hint']}; full.append((len(ok)==len(sub),len(ok),obj['pivot'],sub,ok))
                comp,n,q,sub,ok=max(full,key=lambda x:x[:2]);
                if n:
                    if q>=2**64:want.add(q)
                    node={'pivot':q,'cases':{k:mk(sub[k],v) for k,v in ok.items()}}
                    if name=='H2':
                        for k in ('4','6'):
                            if k in ok:continue
                            nested=sorted(HERE.glob(f'AssistTwentyTwoH2Under{k}Split*.json'))
                            if not nested:continue
                            b=read(nested[-1]); w=b['pivot']; cc,ct=child_domain(sub[k],(19,),w)
                            assert b['domain']==list(map(int,cc)) and b['tail']==ct
                            bc={j:mk(cc[j],v) for j,v in b['cases'].items() if v['strict_hint']}
                            if bc:
                                if w>=2**64:want.add(w)
                                node['cases'][k]={'pivot':w,'cases':bc}
            if node:
                if name=='H2':cases['2']=node
                else:cases['10']={'pivot':y,'cases':{'2':node}};want.add(y)
        if not cases:print('no strict subset'); return
        for d in (R/'Round3',R/'Round4',R/'Round5',R/'Round6',HERE):
            for f in sorted(d.glob('*Packet.json'))+([R/'Round3'/'SevenF22.json'] if d==R/'Round3' else []):
                labs.update({q:c for q,c in read(f).get('ecpp',{}).items() if int(q) in want})
        missing=sorted(want-set(map(int,labs))); print('mint',len(missing),flush=True)
        for i in range(0,len(missing),12):
            part=missing[i:i+12]; cp=run(['wsl','-d','Ubuntu','--',GP,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in part),text=True,capture_output=True,check=True,timeout=120)
            chains=[json.loads(line) for line in cp.stdout.splitlines() if line.startswith('[')]; assert [c[0][0] for c in chains]==part
            labs.update({str(c[0][0]):c for c in chains})
        tag='Supplement' if a.mode=='supplement' else ''
        tmp=HERE/f'AssistTwentyTwo{tag}Pending.json'; store(tmp,{'key':[7,24],'first':22,'proof':{'pivot':p,'cases':{'1':{'pivot':z,'cases':cases}}},'ecpp':labs})
        result=verify(tmp); tmp.replace(HERE/f'AssistTwentyTwo{tag}Packet.json');store(HERE/f'AssistTwentyTwo{tag}Receipt.json',result)
        print('leaves',len(result['strict_leaf_paths']),'wall',round(perf_counter()-t,3),flush=True)

if __name__=='__main__':main()
