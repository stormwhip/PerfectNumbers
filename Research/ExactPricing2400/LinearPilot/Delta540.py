"""Conditional delta proof after exact replay of the Q540 receipt."""
import argparse,json,sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from hashlib import sha256
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from PowerCutoff540 import F,R,BASE_R,BOTH_R,BOTH_PIN,PIN,pinned,windows,refined,need,no_scan,P,S,prime,POWER,unit_projection
from PowerResidueJoin import join_power
from OwnerProfile142 import H,execute as mass_proof
from Cofactor import join
from ReusePlan import pieces

REF='2e6430d7acb1404c9d5e05400c20262ea4a514eb9bca1a59b5d07a504c73b649'
Q0=10**540
K0=10**144
CAP=100_000_000


def census(Q,K):
    F.R=BASE_R;windows.cache_clear()
    need(not any(x[0]==103 for x in windows(K,Q)),'nonempty historical C census')
    F.R=R;windows.cache_clear()
    K_A=K*BOTH_R//R
    need(K_A*R<=K*BOTH_R<(K_A+1)*R,'opposite block correction')
    rows,traces=refined(K_A,Q,no_scan,ell_only=269)
    need(not traces,'unexpected odd refinement')
    return rows


def inherited(data,scope):
    fields=('Q','K','K_A','A_R','C_R_for_mass','C_R_for_census','base','both')
    facts=(str(Q0),str(K0),str(K0*BOTH_R//R),R,BOTH_R,BASE_R,PIN,BOTH_PIN)
    need(tuple(data[k] for k in fields)==facts and not data['refinements'],'changed Q540 proof scope')
    out={}
    for row in data['tests']:
        key=tuple(row['key'])
        need(key in scope and key not in out,'missing, repeated, or wrong old key')
        need(row['power']==key[2],'wrong inherited power or direction')
        need((row['lower'],row['upper'],row['U'])==(R,scope[key],scope[key]),'wrong inherited interval')
        need(row['result']['excluded'] is True and row['result']['tested']==0,'inherited interval not excluded')
        out[key]=R,scope[key]
    need(out.keys()==scope.keys(),'missing old scope')
    return out


def partition(old,scope):
    result=[]
    for key,U in sorted(scope.items()):
        need(key[0]==269 and U>=R,'new interval outside scope')
        prev=old.get(key)
        overlap=None if prev is None else (max(R,prev[0]),min(U,prev[1]))
        if overlap and overlap[0]>overlap[1]:overlap=None
        gaps=[(R,U)] if overlap is None else pieces(R,U,*overlap)
        all_parts=sorted(gaps+([overlap] if overlap else []))
        need(all_parts[0][0]==R and all_parts[-1][1]==U and all(l<=h for l,h in all_parts)
             and all(b+1==c for (_,b),(c,_) in zip(all_parts,all_parts[1:])),'wrong new partition')
        result.append(dict(key=key,power=key[2],interval=(R,U),inherited=overlap,gaps=gaps))
    return result


def choose(task,cap):
    key,lo,hi=task;l,c,a=key
    if key in POWER:
        p=POWER[key];unit_projection(c,p)
        try:return join_power(F.A,l,a,c,lo,hi,p,cap=cap)
        except ValueError as ex:
            if str(ex)!='prime-power filter not used in primary groups':raise
    return join(F.A,l,a,c,lo,hi,F.P,list_cap=16_000_000,cost_cap=cap)


def run(task):
    projected=choose(task,-1).get('projected_pairs',0)
    need(projected<=CAP,'projected gap exceeds cap')
    exact=choose(task,CAP)
    need(exact['excluded'] is True and exact['candidates']<=CAP,('open or oversized gap',task))
    key,lo,hi=task
    print(task,exact,flush=True)
    return dict(key=key,power=key[2],interval=(lo,hi),projected=projected,result=exact)


def previous():
    raw=(H/'Budget144Q540Power.json').read_bytes().replace(b'\r\n',b'\n')
    need(sha256(raw).hexdigest()==REF,'Q540 exact replay receipt changed')
    d=json.loads(raw)
    return d,inherited(d,census(Q0,K0))


def execute(factor,budget,workers):
    Q=factor*10**539;K=10**budget
    need(Q<Q0 and Q>max(F.A,F.C) and Q**5>F.B,'Euler threshold scope')
    pinned('Budget75Q572.json',PIN,R,[1013173907])
    pinned('Budget75Q573Both.json',BOTH_PIN,BOTH_R,[646176364,1697759404])
    for l,p,z,t in ((269,P,F.A,S),(103,S,F.C,1)):
        need(prime(l) and z%2 and z%l and z*t*(p-1)==p**l-1,'uncertified order progression')
    d,old=previous();parts=partition(old,census(Q,K))
    jobs=[(p['key'],lo,hi) for p in parts for lo,hi in p['gaps']]
    need(all(choose(job,-1).get('projected_pairs',0)<=CAP for job in jobs),'projected gap exceeds cap')
    if (factor,budget)==(1,145):
        from OwnerProfile145 import execute as prove145
        raw=(H/'Budget145Q539Mass.json').read_bytes().replace(b'\r\n',b'\n')
        need(sha256(raw).hexdigest()=='c565b741540a0c65cc3e78ac5411b14ff731f3f46373055e6bebafa53edfa0cc','changed K145 mass receipt')
        met=prove145(K,Q)
        need(met==json.loads(raw),'K145 mass replay mismatch')
        need(set(d['mass']['satellites'])<=set(met['satellites']),'baseline satellite support lost')
    else:
        met=mass_proof(K,Q)
        need(met['satellites']==d['mass']['satellites'],'changed ordinary support')
    print('mass proof',met['mass'],flush=True)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results=list(pool.map(run,jobs))
    return dict(Q=str(Q),K=str(K),K_A=str(K*BOTH_R//R),base=REF,cap=CAP,mass=met,partition=parts,tests=results)


def controls():
    from copy import deepcopy
    d,old=previous();sc=census(Q0,K0)
    need(all(not row['gaps'] for row in partition(old,sc)),'old threshold has new pairs')
    for field,value in (('key',[269,11,99]),('power',99),('lower',R+1),('upper',R)):
        bad=deepcopy(d);bad['tests'][0][field]=value
        try:inherited(bad,sc)
        except ValueError:pass
        else:raise ValueError('mutation accepted: '+field)
    k=(269,7,1)
    r,=partition({k:(R+3,R+5)},{k:R+8})
    need(r['gaps']==[(R,R+2),(R+6,R+8)],'two-sided gap partition')
    print('PASS archived scope and wrong key/power/interval rejections')


if __name__=='__main__':
    need(__debug__,'frozen helpers require assertions')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--factor',type=int,default=5)
    ap.add_argument('--budget',type=int,default=144)
    ap.add_argument('--workers',type=int,default=2)
    ap.add_argument('--out',type=Path)
    ap.add_argument('--compare',type=Path)
    ap.add_argument('--self-test',action='store_true')
    a=ap.parse_args()
    if a.self_test:controls();raise SystemExit(0)
    tick=perf_counter();z=json.loads(json.dumps(execute(a.factor,a.budget,a.workers)))
    if a.compare:need(z==json.loads(a.compare.read_bytes()),'delta receipt mismatch')
    if a.out:
        with a.out.open('x',encoding='ascii') as f:json.dump(z,f,indent=1);f.write('\n')
    print('COMPLETE',len(z['partition']),len(z['tests']),sum(t['result']['candidates'] for t in z['tests']),perf_counter()-tick)
