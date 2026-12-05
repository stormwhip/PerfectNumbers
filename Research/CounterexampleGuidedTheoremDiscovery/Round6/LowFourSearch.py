"""Bounded specialized (7,24):f4 discovery; all output stays in LowFour* files."""
import argparse
import json
from pathlib import Path
import sys
from time import perf_counter

HERE=Path(__file__).resolve().parent
R3=HERE.parent/'Round3'
sys.path.insert(0,str(R3))
from SevenSearch import B,C,Q,Trial,child_domain,read,store

P=191484985315002507059575003306297215866032107812407901
ROOT=[(7,24),(Q,4)]
BAD=(19,3)


def grow(t,rows,prior):
    a=t.a; start=perf_counter(); state=C.State(rows,absent=(3,))
    assert not state.conflict and state.bad==BAD
    roots,edges=t.seed(rows,state,prior,True)
    seen=set(roots)|{q for q,z in edges}|set(state.rows)|set(BAD)|{2}
    checked=set(); best=(0,None); floors=[]; stall=False
    for i in range(a.rounds+1):
        ff=C.Forest(state,roots,edges,a.head,record=True)
        value,mark=ff.lower(); floors.append(len(str(value))-1)
        if value>best[0]: best=value,{'roots':roots[:],'owners':edges[:],'head':a.head}
        if value>B or perf_counter()-start>=a.seconds or i==a.rounds or len(checked)>=a.witnesses: break
        witness=sorted(ff.witness(mark),key=lambda x:(-x[2],x[0]))
        n=0
        for z,e,c in witness:
            for h in ([e] if c>1 else [])+([e+2,e+4,e+6] if stall else []):
                if (z,h) in checked or not C.permitted(z,h,BAD) or z.bit_length()*h>a.witness_bits: continue
                if perf_counter()-start>=a.seconds or len(checked)>=a.witnesses: break
                checked.add((z,h))
                for q in sorted(t.factors(z,h)-seen):
                    seen.add(q); n+=1
                    if state.D%q==0: roots.append(q)
                    else: edges.append([q,z])
        if not n:
            if stall: break
            stall=True
    return {'floor':len(str(best[0]))-1,'strict':best[0]>B,'floors':floors,'forest':best[1],
            'witnesses':len(checked),'seconds':round(perf_counter()-start,3)}


def main():
    sys.set_int_max_str_digits(0)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('g',type=int,nargs='+',choices=range(2,21,2));p.add_argument('--tag',required=True)
    p.add_argument('--seconds',type=float,default=32);p.add_argument('--limit',type=int,default=9000)
    p.add_argument('--axis',type=int);p.add_argument('--only',nargs='+',type=int)
    p.add_argument('--scan',action='store_true');p.add_argument('--prior');p.add_argument('--head',type=int,default=64)
    a=p.parse_args(); assert a.tag.isalnum() and (not a.prior or a.prior.isalnum())
    old=read(R3/'SevenTrialF4.json')['records']['4']['split']
    fs=sorted(R3.glob('SevenFactors*.json'))+[R3/'SevenSharedFactors.json']+sorted(HERE.glob('LowFour*Factors.json'))
    cfg=argparse.Namespace(donors=False,no_bank=False,resume=False,tag=a.tag,factor_source=[x for x in fs if x.exists()],
      bits=1600,prime_bits=1700,witness_bits=2500,rounds=90,witnesses=420,seconds=a.seconds,head=a.head,
      edges=850,limit=a.limit)
    t=Trial(cfg); ds,tail=child_domain(ROOT,BAD,P)
    assert list(map(int,ds))==list(range(2,21,2)) and tail==44
    dest=HERE/f'LowFour{a.tag}.json'; rec={}
    prev=read(HERE/f'LowFour{a.prior}.json') if a.prior else {}
    for g in a.g:
        k=str(g); rows=ds[k]
        prior=prev.get(k,{}).get('direct',old['cases'].get(k,{})).get('forest')
        if a.scan:
            st=C.State(rows,absent=(3,)); axes=[]
            for pivot in sorted(t.roots(rows,st),reverse=True)[:12]:
                sub,end=child_domain(rows,BAD,pivot);axes.append([pivot,list(map(int,sub)),end])
            print(g,axes,flush=True);rec[k]={'axes':axes}
        elif a.axis:
            sub,end=child_domain(rows,BAD,a.axis); assert t.primehint(a.axis)
            r=rec[k]={'pivot':a.axis,'domain':list(map(int,sub)),'tail':end,'cases':{}}
            for h,child in sub.items():
                if a.only and int(h) not in a.only: continue
                oldcase=prev.get(k,{}).get('cases',{}).get(h,{})
                result=oldcase if oldcase.get('strict') else grow(t,child,oldcase.get('forest',prior))
                r['cases'][h]=result;store(dest,rec); print(g,h,result['floor'],result['strict'],result['seconds'],flush=True)
        else:
            result=grow(t,rows,prior);rec[k]={'direct':result}
            print(g,result['floor'],result['strict'],result['seconds'],flush=True)
        store(dest,rec);store(HERE/f'LowFour{a.tag}Factors.json',t.factbook)

if __name__=='__main__': main()
