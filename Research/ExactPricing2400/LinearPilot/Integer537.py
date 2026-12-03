"""Exact integer Q537 cutoff, after independent fractional and predecessor replays."""
import argparse,json,sys
from pathlib import Path
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Integer537Plan import Q,K,FRAC_PIN,partitions
from Delta538 import CAP,LIST_CAP,projection,need,pinned_json,jsonable,C7,C7_GAP as FRACTIONAL_C7_GAP
from OwnerProfile145 import execute as prove_mass

MASS_PIN='3398ed1033eb8d13e2bed8722494cca6fe8030646cbd650699e27947328b6161'
C7_GAP=(171664095458798774752,195032209867186527263)


def scope():
    parts=partitions()
    tasks=[(p['key'],lo,hi) for p in parts for lo,hi in p['gaps']]
    need(len(parts)==10 and len(tasks)==8 and len(set(tasks))==8 and
         [x for x in tasks if x[0]==C7]==[(C7,*C7_GAP)] and C7_GAP[0]==FRACTIONAL_C7_GAP[1]+1,
         'integer interval inventory changed')
    plans=[]
    for task in tasks:
        p=projection(task,-1)
        need((p.get('projected_pairs') is not None and len(p.get('sizes',[]))==2 and
              sum(p['sizes'])<=LIST_CAP and p['projected_pairs']<=CAP) or
             (p.get('excluded') is True and p.get('candidates')==0), 'integer predicted pair or allocation cap')
        plans.append(p)
    need(sum(p.get('projected_pairs',0) for p in plans)==17_300_689,'integer projected scope changed')
    return parts,tasks,plans


def execute():
    parts,tasks,plans=scope()
    expected=pinned_json('Budget147Q537Mass.json',MASS_PIN)
    met=prove_mass(K,Q)
    need(met==expected,'integer mass replay mismatch')
    old=pinned_json('Budget147Q12e536Delta.json',FRAC_PIN)
    need(met['satellites']==old['mass']['satellites'],'integer satellite support changed')
    print('mass proof',met['mass'],flush=True)
    results=[]
    for task,plan in zip(tasks,plans):
        key,lo,hi=task
        rs=projection(task,CAP)
        need(rs['excluded'] is True and 0<=rs['tested']<=rs['candidates']<=CAP,'integer unchecked or oversized gap')
        if key==C7:need(rs['sizes']==plan['sizes'] and sum(rs['sizes'])<=LIST_CAP,'integer c7 allocation changed')
        print(task,rs,flush=True)
        results.append(dict(key=key,power=key[2],interval=(lo,hi),projected=plan.get('projected_pairs',0),lists=plan.get('sizes',[]),result=rs))
    return dict(Q=str(Q),K=str(K),base=FRAC_PIN,mass_pin=MASS_PIN,mass=met,cap=CAP,list_cap=LIST_CAP,partition=parts,tests=results)


if __name__=='__main__':
    need(__debug__,'frozen helpers require assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--self-test',action='store_true');p.add_argument('--compare',type=Path);p.add_argument('--out',type=Path)
    a=p.parse_args()
    if a.self_test:
        parts,tasks,plans=scope();print('PASS',len(parts),len(tasks),sum(p.get('projected_pairs',0) for p in plans));raise SystemExit(0)
    start=perf_counter();z=jsonable(execute())
    if a.compare:need(z==json.loads(a.compare.read_bytes()),'integer receipt differs')
    if a.out:
        with a.out.open('x',encoding='ascii') as f:json.dump(z,f,indent=1);f.write('\n')
    print('COMPLETE',len(z['tests']),sum(row['result']['candidates'] for row in z['tests']),perf_counter()-start)
