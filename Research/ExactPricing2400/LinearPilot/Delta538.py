"""Fractional 12*10^536 cutoff conditional on exact Q538 and predecessor replays."""
import argparse,json,sys
from pathlib import Path
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Delta539 import (F,R,BOTH_R,Q as OLD_Q,K as OLD_K,need,census,partition,jsonable,prepare,
                      pinned_json,REF539,REF,CAP,LIST_CAP,GROUPS,SIZES,C7,MASS_PIN as OLD_MASS_PIN)
from Delta540 import choose
from OwnerProfile145 import execute as prove_mass

Q=12*10**536
K=10**147
REF538='2b149180d487cb60be7728d91c9d968a45e771e356981933cf42566bcab2e23c'
MASS_PIN='cfa9312c5c4b46168090778ceb3d4a94dc9609eae18a7565f816e9016fb5bb6d'
C7_GAP=(38914041855309895281,171664095458798774751)


def check_prior(d,parts,tasks):
    need((d['Q'],d['K'],d['K_A'],d['base540'],d['base539'],d['mass_pin'],d['cap'],d['c7_list_cap'])==
         (str(OLD_Q),str(OLD_K),str(OLD_K*BOTH_R//R),REF,REF539,OLD_MASS_PIN,CAP,LIST_CAP),'wrong Q538 scope')
    need(d['partition']==jsonable(parts),'changed Q538 partitions')
    observed=[]
    for row in d['tests']:
        key=tuple(row['key']);lo,hi=row['interval'];result=row['result']
        need(row['power']==key[2] and result['excluded'] is True and 0<=result['tested']<=result['candidates']<=CAP,
             'wrong Q538 power or unresolved gap')
        observed.append((key,lo,hi))
    need(observed==tasks,'wrong, missing, or repeated Q538 gap')
    for row in d['tests']:
        if tuple(row['key'])==C7:
            r=row['result']
            need(r['groups']==GROUPS and r['sizes']==SIZES and r['power_modulus']==49,'changed Q538 allocation')


def inventory():
    _,parts,principal,other=prepare()
    prev=pinned_json('Budget146Q538Delta.json',REF538)
    check_prior(prev,parts,[principal,*other])
    closed={p['key']:(R,p['interval'][1]) for p in parts}
    current=partition(closed,census(Q,K))
    tasks=[(p['key'],lo,hi) for p in current for lo,hi in p['gaps']]
    need(len(current)==10 and len(tasks)==8 and [t for t in tasks if t[0]==C7]==[(C7,*C7_GAP)],'unexpected fractional scope')
    return prev,current,tasks


def projection(task,cap):
    if task[0]==C7:
        from Delta539 import unit_projection,join_power
        unit_projection(7,7)
        l,h=task[1:];z=join_power(F.A,269,1,7,l,h,7,cap=cap,list_cap=LIST_CAP)
        need(z['groups']==GROUPS and z['sizes']==SIZES and sum(z['sizes'])<=LIST_CAP and
             z['power_modulus']==49,'changed fractional c7 allocation')
        return z
    return choose(task,cap)


def gap(task):
    estimate=projection(task,-1).get('projected_pairs',0)
    need(estimate<=CAP,'projected pair cap exceeded')
    if task[0]!=C7:
        # The frozen small-gap kernel has an individual list cap of 16m.
        # Its planning receipt exposes both list sizes; check aggregate too.
        plan=projection(task,-1)
        need(sum(plan.get('sizes',()))<=LIST_CAP,'non-c7 aggregate list cap exceeded')
    result=projection(task,CAP)
    need(result['excluded'] is True and result['candidates']<=CAP,'actual pair cap or unresolved gap')
    key,lo,hi=task
    print(task,result,flush=True)
    return dict(key=key,power=key[2],interval=(lo,hi),projected=estimate,result=result)


def execute():
    prev,parts,tasks=inventory()
    # Fail before expensive replay if any estimated gap falls outside scope.
    need(all(projection(t,-1).get('projected_pairs',0)<=CAP for t in tasks),'fractional projected pair cap')
    expected=pinned_json('Budget147Q12e536Mass.json',MASS_PIN)
    met=prove_mass(K,Q)
    need(met==expected and set(prev['mass']['satellites'])<=set(met['satellites']),'fractional mass replay mismatch')
    print('mass proof',met['mass'],flush=True)
    tests=[gap(t) for t in tasks]
    return dict(Q=str(Q),K=str(K),K_A=str(K*BOTH_R//R),base538=REF538,mass_pin=MASS_PIN,
                mass=met,cap=CAP,list_cap=LIST_CAP,partition=parts,tests=tests)


def controls():
    from copy import deepcopy
    d,parts,tasks=inventory();_,old,p,other=prepare()
    for field,value in (('key',[269,7,2]),('power',99),('interval',[R,R])):
        bad=deepcopy(d);bad['tests'][0][field]=value
        try:check_prior(bad,old,[p,*other])
        except ValueError:pass
        else:raise ValueError('mutated inherited gap accepted '+field)
    plans=[projection(t,-1) for t in tasks]
    need(all(p.get('projected_pairs',0)<=CAP and sum(p.get('sizes',[]))<=LIST_CAP for p in plans),'fractional plan cap')
    print('PASS',len(parts),len(tasks),sum(p.get('projected_pairs',0) for p in plans),flush=True)


if __name__=='__main__':
    need(__debug__,'frozen helpers require assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path)
    p.add_argument('--compare',type=Path)
    p.add_argument('--self-test',action='store_true')
    a=p.parse_args()
    if a.self_test:controls();raise SystemExit(0)
    t=perf_counter();z=jsonable(execute())
    if a.compare:need(z==json.loads(a.compare.read_bytes()),'fractional receipt mismatch')
    if a.out:
        with a.out.open('x',encoding='ascii') as f:json.dump(z,f,indent=1);f.write('\n')
    print('COMPLETE',len(z['tests']),sum(x['result']['candidates'] for x in z['tests']),perf_counter()-t)
