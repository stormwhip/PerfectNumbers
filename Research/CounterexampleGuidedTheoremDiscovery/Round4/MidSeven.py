"""Proof discovery only for f22:g1, with full third domain and bounded selection."""
import argparse
import json
from pathlib import Path
from subprocess import run
import sys
from time import perf_counter

HERE=Path(__file__).resolve().parent
R3=HERE.parent/'Round3'
sys.path.insert(0,str(R3))
from SevenSearch import B,C,Q,Trial,child_domain,read,store
from SevenReplay import verify

Z=7225131033866756329463
GP='/home/storm/opt/p19-tools/usr/bin/gp'


def setup():
    source=read(R3/'SevenTrialF22.json')
    split=source['records']['22']['split']; p=split['pivot']; first=[(7,24),(Q,22)]
    ds,tail=child_domain(first,(19,),p)
    assert list(ds)==['1','2'] and tail==7
    rows=ds['1']; kids,tail=child_domain(rows,(19,),Z)
    return source,split,p,rows,kids,tail


def main():
    sys.set_int_max_str_digits(0)
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode',choices=['screen','grow','pack','height4'])
    ap.add_argument('--only',type=int,nargs='+')
    ap.add_argument('--seconds',type=float,default=30)
    ap.add_argument('--count',type=int,default=4)
    a=ap.parse_args(); t=perf_counter()
    source,s,p,rows,kids,tail=setup()
    dest=HERE/'MidSevenTrial.json'
    cfg=argparse.Namespace(**source['config']); cfg.factor_source=[R3/'SevenSharedFactors.json']; cfg.resume=False
    cfg.preserve=True; cfg.seconds=a.seconds; cfg.witnesses=750; cfg.rounds=100
    cold_prior=R3/'SevenTrialN22V1P7225131033866756329463.json'
    prior=s['cases']['1']['forest']; prev=read(cold_prior)['cases'] if cold_prior.exists() else {}
    obj=read(dest) if dest.exists() else {'outer':p,'pivot':Z,'domain':list(map(int,kids)),'tail':tail,'screen':{},'growth':{}}
    assert obj['domain']==list(map(int,kids)) and obj['tail']==tail
    cache=HERE/'MidSevenFactors.json'
    if cache.exists():cfg.factor_source.append(cache)
    if a.mode=='screen':
        cfg.limit=0; cfg.rounds=0
        trial=Trial(cfg)
        for h,rr in kids.items():
            st=C.State(rr)
            rt,ed=trial.seed(rr,st,prev.get(h,{}).get('forest',prior),True)
            forest={'roots':rt,'owners':ed,'head':64}
            v=C.Forest(st,rt,ed,64).lower()[0]
            rec={'best_floor':len(str(v))-1,'strict_hint':v>B,'forest':forest}
            old=prev.get(h)
            if old:
                q=old['forest']; ov=C.Forest(st,q['roots'],q['owners'],q['head']).lower()[0]
                if ov>v: rec=old
            obj['screen'][h]=rec
            print(h,rec['best_floor'],rec['strict_hint'],flush=True)
        store(dest,obj)
    elif a.mode=='grow':
        trial=Trial(cfg)
        recs={**obj['screen'],**obj['growth']}
        selected=list(map(str,a.only)) if a.only else sorted((h for h in kids if not recs[h]['strict_hint']),key=lambda h:-recs[h]['best_floor'])[:a.count]
        for h in selected:
            if recs[h]['strict_hint']: continue
            rt=trial.search(kids[h],recs[h]['forest'])
            obj['growth'][h]=rt
            print(h,rt['best_floor'],rt['strict_hint'],rt['cold_floor'],rt['seconds'],flush=True)
            store(dest,obj);store(cache,trial.factbook)
    elif a.mode=='height4':
        # A previously forced 80-digit root yields a four-value exact refinement.
        trial=Trial(cfg); r4=kids['4']; q=max(obj['screen']['4']['forest']['roots'])
        ds,qt=child_domain(r4,(19,),q); assert list(ds)==['2','4','6','8'] and qt==18
        rr=read(HERE/'MidSevenHeight4.json') if (HERE/'MidSevenHeight4.json').exists() else {'pivot':q,'tail':qt,'cases':{}}
        for h,r in ds.items():
            if a.only and int(h) not in a.only: continue
            old=rr['cases'].get(h)
            if old and old['strict_hint']: continue
            v=trial.search(r,(old or obj['growth'].get('4',obj['screen']['4']))['forest'])
            rr['cases'][h]=v
            store(HERE/'MidSevenHeight4.json',rr)
            print('4',h,v['best_floor'],v['strict_hint'],v['cold_floor'],v['seconds'],flush=True)
    else:
        trial=Trial(cfg)
        recs={**obj['screen'],**obj['growth']}
        strict={h:r['forest'] for h,r in recs.items() if r['strict_hint']}
        assert strict
        # Keep the proven graph, pruning by broad chunks only; exact inequality is recomputed.
        from SevenPack import compact
        strict={h:compact(kids[h],f,128) for h,f in strict.items()}
        want={p,Z}
        leaves=list(strict.values())
        if '4' not in strict and (HERE/'MidSevenHeight4.json').exists():
            h4=read(HERE/'MidSevenHeight4.json'); q=h4['pivot']
            ds,qt=child_domain(kids['4'],(19,),q); assert qt==h4['tail']
            sub={h:compact(ds[h],v['forest'],128) for h,v in h4['cases'].items() if v['strict_hint']}
            if sub:
                want.add(q); leaves.extend(sub.values()); strict['4']={'pivot':q,'cases':sub}
        for v in leaves:
            want.update(q for q in v['roots']+[q for q,z in v['owners']] if q>=2**64)
        have={str(q):trial.book[q] for q in sorted(want) if trial.certified(q)}
        for path in sorted(R3.glob('SevenF*.json')):
            if path.stem.removeprefix('SevenF').isdigit():
                for q,chain in read(path)['ecpp'].items():
                    if int(q) in want:
                        have.setdefault(q,chain)
        need=sorted(want-set(map(int,have)))
        print(f'packed {len(strict)} strict candidates, ECPP reused={len(have)} new={len(need)} wall={perf_counter()-t:.2f}s',flush=True)
        for i in range(0,len(need),12):
            part=need[i:i+12]
            v=run(['wsl','-d','Ubuntu','--',GP,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in part),timeout=180,check=True,capture_output=True,text=True)
            chains=[json.loads(line) for line in v.stdout.splitlines() if line.startswith('[')]
            assert [c[0][0] for c in chains]==part
            have.update({str(c[0][0]):c for c in chains})
        tag='Nested' if '4' in strict and 'pivot' in strict['4'] else ''
        dest=HERE/f'MidSeven{tag}Packet.json'
        pending=HERE/f'MidSeven{tag}Pending.json'
        store(pending,{'key':[7,24],'first':22,'proof':{'pivot':p,'cases':{'1':{'pivot':Z,'cases':strict}}},'ecpp':have})
        tick=perf_counter(); r=verify(pending); pending.replace(dest); store(HERE/f'MidSeven{tag}Receipt.json',r)
        print('cold wall',round(perf_counter()-tick,3),'strict',list(strict),'missing',r['proof']['cases']['1']['missing'],'ecpp',len(have),flush=True)
    print(a.mode,'wall',round(perf_counter()-t,3),flush=True)


if __name__=='__main__':
    main()
