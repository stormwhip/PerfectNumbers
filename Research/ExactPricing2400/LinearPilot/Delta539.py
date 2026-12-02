"""Exact Q538 delta, conditional on replaying the pinned Q540 then Q539 proofs."""
import argparse,json,sys
from hashlib import sha256
from pathlib import Path
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Delta540 import (F,H,R,BOTH_R,BOTH_PIN,PIN,pinned,POWER,unit_projection,join_power,
                      census,previous,partition,need,run,REF,P,S,prime)
from OwnerProfile145 import execute as mass_proof

OLD_Q=10**539
OLD_K=10**145
Q=10**538
K=10**146
REF539='190b8dd15b92c44dc1a5a6efc7fb3eaf3bcbaf1c7f844b548057d3c5187ed97e'
MASS_PIN='e05d889829439c37d90a35a87ec2000cb637648e188565960aec5a03a07580e3'
CAP=100_000_000
LIST_CAP=20_000_000
C7=(269,7,1)
GROUPS=[[538,49,71,127,211,281],[29,43,113,197,239,337]]
SIZES=[1_296_000,17_547_264]
C7_GAP=(7764372123702149621,38914041855309895280)


def jsonable(obj):return json.loads(json.dumps(obj))


def pinned_json(name,digest):
    raw=(H/name).read_bytes().replace(b'\r\n',b'\n')
    need(sha256(raw).hexdigest()==digest,'changed exact receipt: '+name)
    return json.loads(raw)


def checked_previous(data,old):
    need((data['Q'],data['K'],data['K_A'],data['base'],data['cap'])==
         (str(OLD_Q),str(OLD_K),str(OLD_K*BOTH_R//R),REF,CAP),'wrong Q539 scope')
    scope=census(OLD_Q,OLD_K)
    parts=partition(old,scope)
    need(data['partition']==jsonable(parts),'Q539 inherited orientation or interval partition changed')
    expected=[(p['key'],lo,hi) for p in parts for lo,hi in p['gaps']]
    actual=[]
    for t in data['tests']:
        key=tuple(t['key']);lo,hi=t['interval']
        need(key in scope and t['power']==key[2],'wrong Q539 key or represented power')
        need(t['result']['excluded'] is True and 0<=t['result']['tested']<=t['result']['candidates']<=CAP,
             'Q539 arithmetic gap not excluded')
        actual.append((key,lo,hi))
    need(actual==expected,'missing or duplicated exact Q539 arithmetic gap')
    # Q540 intervals remain independently closed even if a new Q539 key is
    # tighter or absent. Both receipts are for the same y orientation and R.
    return {key:(R,max(old.get(key,(R,0))[1],scope.get(key,0))) for key in old.keys()|scope.keys()}


def c7(task,planning=False):
    key,lo,hi=task
    need(key==C7 and (lo,hi)==C7_GAP,'changed c7 gap')
    unit_projection(7,7)
    args=(F.A,269,1,7,lo,hi,7)
    plan=join_power(*args,cap=-1,list_cap=LIST_CAP)
    need(plan['groups']==GROUPS and plan['sizes']==SIZES and plan['power_modulus']==49 and
         sum(plan['sizes'])<=LIST_CAP and 0<plan['projected_pairs']<=CAP,'changed c7 allocation or cap')
    if planning:return plan
    exact=join_power(*args,cap=CAP,list_cap=LIST_CAP)
    need(exact['groups']==GROUPS and exact['sizes']==SIZES and exact['excluded'] is True and
         exact['candidates']<=CAP,'c7 gap unresolved')
    print(task,exact,flush=True)
    return dict(key=key,power=1,interval=(lo,hi),projected=plan['projected_pairs'],result=exact)


def prepare():
    pinned('Budget75Q572.json',PIN,R,[1013173907])
    pinned('Budget75Q573Both.json',BOTH_PIN,BOTH_R,[646176364,1697759404])
    for l,p,z,t in ((269,P,F.A,S),(103,S,F.C,1)):
        need(prime(l) and z%2 and z%l and z*t*(p-1)==p**l-1,'uncertified cyclotomic progression')
    _,old=previous()
    previous539=pinned_json('Budget145Q539Delta.json',REF539)
    closed=checked_previous(previous539,old)
    parts=partition(closed,census(Q,K))
    jobs=[(p['key'],lo,hi) for p in parts for lo,hi in p['gaps']]
    principal=[j for j in jobs if j[0]==C7]
    need(len(principal)==1,'expected one c7 delta')
    return previous539,parts,principal[0],[j for j in jobs if j[0]!=C7]


def execute():
    prev,parts,principal,other=prepare()
    plan=c7(principal,planning=True)
    archived=pinned_json('Budget146Q538Mass.json',MASS_PIN)
    mass=mass_proof(K,Q)
    need(mass==archived and set(prev['mass']['satellites'])<=set(mass['satellites']),'Q538 mass replay mismatch')
    print('mass proof',mass['mass'],flush=True)
    # Sequential joins: the two large c7 lists are never concurrent with another bin.
    tests=[c7(principal),*(run(job) for job in other)]
    return dict(Q=str(Q),K=str(K),K_A=str(K*BOTH_R//R),base540=REF,base539=REF539,
                mass_pin=MASS_PIN,mass=mass,cap=CAP,c7_list_cap=LIST_CAP,c7_plan=plan,partition=parts,tests=tests)


def controls():
    from copy import deepcopy
    oldref,old=previous();d=pinned_json('Budget145Q539Delta.json',REF539)
    for field,value in (('power',99),('key',[269,7,2]),('interval',[R,R])):
        bad=deepcopy(d);bad['tests'][0][field]=value
        try:checked_previous(bad,old)
        except ValueError:pass
        else:raise ValueError('mutation accepted: '+field)
    _,parts,j,jobs=prepare()
    plan=c7(j,True)
    print('PASS',len(parts),len(jobs)+1,plan,flush=True)


if __name__=='__main__':
    need(__debug__,'frozen helpers require assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path)
    p.add_argument('--compare',type=Path)
    p.add_argument('--self-test',action='store_true')
    a=p.parse_args()
    if a.self_test:controls();raise SystemExit(0)
    t=perf_counter();z=jsonable(execute())
    if a.compare:need(z==json.loads(a.compare.read_bytes()),'Q538 delta mismatch')
    if a.out:
        with a.out.open('x',encoding='ascii') as f:json.dump(z,f,indent=1);f.write('\n')
    print('COMPLETE',len(z['tests']),sum(x['result']['candidates'] for x in z['tests']),perf_counter()-t)
