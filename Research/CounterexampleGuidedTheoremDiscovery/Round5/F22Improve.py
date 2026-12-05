"""Bounded single-owner exchange and witness growth for three exact f22 residual paths."""
import argparse
import json
from pathlib import Path
import sys
from time import perf_counter
from subprocess import run

HERE=Path(__file__).resolve().parent
R3=HERE.parent/'Round3'; R4=HERE.parent/'Round4'
sys.path[:0]=[str(R4),str(R3)]
from MidSeven import setup,GP
from SevenSearch import B,C,Q,Trial,child_domain,read,store
from SevenPack import compact
from SevenReplay import verify
from sympy import factorint,isprime

LIMIT={'4K2','18','2'}


def state_data():
    source,s,p,_,ds,tail=setup()
    n=read(R4/'MidSevenTrial.json'); h4=read(R4/'MidSevenHeight4.json'); q=h4['pivot']
    ds4,t4=child_domain(ds['4'],(19,),q)
    assert '2' in ds4 and t4==18
    return source,p,n['pivot'],q,{'4K2':(ds4['2'],h4['cases']['2']),'18':(ds['18'],n['growth']['18']),'2':(ds['2'],n['growth']['2'])}


def assess(s,forest,record=False):
    f=C.Forest(s,forest['roots'],forest['owners'],forest['head'],record=record)
    a,m=f.lower()
    return a,list(f.witness(m)) if record else []


def exchange(s,forest,trial,deadline):
    # Safe relabeling only: keep unique ownership; do not move roots or create cycles.
    best=forest; score,w=assess(s,best,True); evaluated=0
    while score<=B and perf_counter()<deadline:
        rt=best['roots']; ed=best['owners']; parents=dict(ed)
        free=set(parents)|set(rt)|set(s.rows)|set(s.bad)|{2}
        proposal=[]; added=[]
        for z,e,c in sorted(w,key=lambda v:-v[2]):
            if perf_counter()>=deadline: break
            if c==1: continue
            if z.bit_length()*e<=2000:
                labels=trial.factors(z,e)
            else:
                labels=set()
            if c>1 and c.bit_length()<165:
                labels=labels|{int(p) for p in factorint(c,limit=3000) if isprime(p)}
            u=C.sigma(z,e)
            added.extend((p,z) for p in labels-free if u%p==0)
            # Every edge in this proposal is witnessed at a specific admissible exponent.
            for p in (labels & parents.keys()):
                if parents[p]==z or u%p: continue
                cur=z
                while cur in parents and cur!=p: cur=parents[cur]
                if cur!=p: proposal.append((p,z))
        improved=False
        if added:
            roots=rt[:]; edges=ed[:]; seen=set(free)
            for p,z in added:
                if p not in seen:
                    if s.D%p==0: roots.append(p)
                    else: edges.append([p,z])
                    seen.add(p)
            candidate={**best,'roots':roots,'owners':edges}
            v,_=assess(s,candidate); evaluated+=1
            if v>score:
                best=candidate; score=v; improved=True
        if not improved:
            # A fresh proof graph needs all retained links, even if donor pairs were not topological.
            for p,z in proposal:
                if perf_counter()>=deadline: break
                edges=[[p0,z0 if p0!=p else z] for p0,z0 in best['owners']]
                candidate={**best,'owners':edges}
                v,_=assess(s,candidate); evaluated+=1
                if v>score:
                    best=candidate; score=v; improved=True; break
        if not improved: break
        score,w=assess(s,best,True)
    return best,score,evaluated


def config(source,seconds,tag):
    a=argparse.Namespace(**source['config']); a.resume=False; a.preserve=True
    a.factor_source=[R3/'SevenSharedFactors.json',R4/'MidSevenFactors.json']
    p=HERE/f'F22{tag}Factors.json'
    if p.exists():a.factor_source.append(p)
    a.seconds=seconds;a.limit=12500;a.bits=1500;a.witnesses=1000;a.rounds=110;a.lookahead=4
    return a


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['improve','pack']); p.add_argument('--target',choices=sorted(LIMIT))
    p.add_argument('--seconds',type=float,default=42); a=p.parse_args()
    source,pv,z,q,ds=state_data(); t=perf_counter()
    if a.mode=='improve':
        name=a.target; st,previous=ds[name]; state=C.State(st)
        trial=Trial(config(source,a.seconds,name)); dest=HERE/f'F22{name}Trial.json'
        forest=(read(dest) if dest.exists() else previous)['forest']
        timeline=[]; v0,_=assess(state,forest)
        for head in (64,96,160):
            cur={**forest,'head':head}; v,_=assess(state,cur)
            timeline.append(['head',head,len(str(v))-1,v>B]);
            if v>v0:forest=cur;v0=v
        f,v,count=exchange(state,forest,trial,perf_counter()+a.seconds/2)
        C.validate_forest(state,f['roots'],f['owners'],f['head'],trial.primehint)
        timeline.append(['exchange',count,len(str(v))-1,v>B]); print(name,timeline,flush=True)
        if v<=B:
            # Trial's seeded growth is optional; retain the stronger exact integer record.
            ret=trial.search(st,f); w,_=assess(state,ret['forest']);timeline.append(['growth',ret['seconds'],len(str(w))-1,w>B]);
            if w>v:f,v=ret['forest'],w
        store(dest,{'rows':st,'forest':f,'floor':len(str(v))-1,'strict':v>B,'timeline':timeline,'seconds':round(perf_counter()-t,3)})
        store(HERE/f'F22{name}Factors.json',trial.factbook)
        print(name,timeline,round(perf_counter()-t,3),flush=True)
    else:
        cases={}; want={pv,z}; leaves=[]
        for name,(rows,_) in ds.items():
            path=HERE/f'F22{name}Trial.json'
            if not path.exists():continue
            rec=read(path)
            if not rec['strict']:continue
            forest=compact(rows,rec['forest'],128); leaves.append(forest)
            if name=='4K2':cases['4']={'pivot':q,'cases':{'2':forest}};want.add(q)
            else:cases[name]=forest
        if not cases:
            print('no strict candidates'); return
        for f in leaves:
            want.update(p for p in f['roots']+[p for p,z0 in f['owners']] if p>=2**64)
        have={}
        for path in list(R3.glob('SevenF*.json'))+[R4/'MidSevenNestedPacket.json']:
            if path.parent==R4 or path.stem.removeprefix('SevenF').isdigit():
                have.update({p:c for p,c in read(path)['ecpp'].items() if int(p) in want})
        missing=sorted(want-set(map(int,have)))
        for i in range(0,len(missing),12):
            batch=missing[i:i+12]
            cp=run(['wsl','-d','Ubuntu','--',GP,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({p}));\n' for p in batch),capture_output=True,text=True,timeout=120,check=True)
            chains=[json.loads(line) for line in cp.stdout.splitlines() if line.startswith('[')]
            assert [c[0][0] for c in chains]==batch
            have.update({str(c[0][0]):c for c in chains})
        path=HERE/'F22Pending.json'; store(path,{'key':[7,24],'first':22,'proof':{'pivot':pv,'cases':{'1':{'pivot':z,'cases':cases}}},'ecpp':have})
        r=verify(path); path.replace(HERE/'F22Packet.json');store(HERE/'F22Receipt.json',r)
        print('strict leaves',len(r['strict_leaf_paths']),'seconds',round(perf_counter()-t,3),flush=True)


if __name__=='__main__':main()
