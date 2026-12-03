"""Conditional exact extension of the replayed Q546 receipt to 24*10^544.

Replay the Q546 proof before this verifier. The digest fixes its exact checked
arithmetic intervals, not a substitute for replaying their exclusions.
"""
import argparse,json,sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from SatelliteCutoff import (F,H,R,BASE_R,BOTH_R,BOTH_PIN,PIN,pinned,windows,
                             refined,need,join,sig,verify,certified)
from ReusePlan import pieces

Q546_PIN='86e49d731d4f621dc6c16b2db38027e14bfface4a85b3a4f069241429543e5bb'
Q0=10**546
Q=24*10**544
K=10**132
K_A=K*BOTH_R//R
CAP=100_000_000
NAMES=('DeepMediumFactors.json','SatelliteFactors.json','DeepSatelliteFactors.json','FinalSatelliteFactors.json')
BASE=H/'Budget132Q546SatelliteCorrected.json'


def no_scan(Z,ell,lower,upper):
    need(upper<lower,'nonempty new roughness scan refused')
    return 0


def model(q):
    F.R=BASE_R;windows.cache_clear()
    need(not any(key[0]==103 for key in windows(K,q)),'nonempty historical C census')
    F.R=R;windows.cache_clear()
    result,traces=refined(K_A,q,scan=no_scan,ell_only=269)
    need(not traces,'unexpected odd refinement')
    return result


def validate_prior(prior,scope):
    expected=(str(Q0),str(K),str(K_A),R,BOTH_R,BASE_R,BOTH_R-1,PIN,BOTH_PIN)
    fields=('Q','K','K_A','A_R','C_R_for_mass','C_R_for_census','owner_cap','base','both')
    need(tuple(prior[k] for k in fields)==expected and not prior['refinements'],'wrong inherited scope')
    checked={}
    for row in prior['tests']:
        key=tuple(row['key'])
        need(key in scope and key not in checked,'wrong or duplicate inherited key')
        need(row['power']==key[2],'wrong inherited power/orientation')
        need((row['U'],row['lower'],row['upper'])==(scope[key],R,scope[key]),'wrong inherited endpoints')
        need(row['result']['excluded'] is True and row['result']['tested']==0,'inherited row not an exact exclusion')
        checked[key]=(row['lower'],row['upper'])
    need(checked.keys()==scope.keys(),'omitted inherited key')
    return checked


def inherited():
    raw=BASE.read_bytes().replace(b'\r\n',b'\n')
    need(sha256(raw).hexdigest()==Q546_PIN,'Q546 arithmetic receipt not exactly pinned')
    p=json.loads(raw)
    return p,validate_prior(p,model(Q0))


def plans(checked,new):
    result=[]
    for key,U in sorted(new.items()):
        lo,hi=R,U
        need(key[0]==269 and lo<=hi,'invalid new interval')
        old=checked.get(key)
        common=None
        if old is not None and max(lo,old[0])<=min(hi,old[1]):
            common=(max(lo,old[0]),min(hi,old[1]))
        gaps=[(lo,hi)] if common is None else pieces(lo,hi,*common)
        cover=sorted(gaps+([common] if common else []))
        need(cover[0][0]==lo and cover[-1][1]==hi and all(a<=b for a,b in cover)
             and all(b+1==c for (_,b),(c,_) in zip(cover,cover[1:])),'incomplete interval partition')
        result.append(dict(key=key,lower=lo,upper=hi,power=key[2],inherited=common,gaps=gaps))
    return result


def check_gap(task):
    key,lo,hi=task
    ell,c,a=key
    kwargs=dict(list_cap=16_000_000)
    plan=join(F.A,ell,a,c,lo,hi,F.P,cost_cap=-1,**kwargs)
    estimate=plan.get('projected_pairs',0)
    need(estimate<=CAP,'projected gap exceeds cap')
    exact=join(F.A,ell,a,c,lo,hi,F.P,cost_cap=CAP,**kwargs)
    need(exact['excluded'] is True and exact['candidates']<=CAP,('open or oversized gap',task))
    print(task,exact,flush=True)
    return dict(key=key,lower=lo,upper=hi,power=a,projected_pairs=estimate,result=exact)


def mass(base):
    hints={}
    for name in NAMES:
        for r,h,ps in json.loads((H/name).read_bytes()):
            need((r,h) not in hints,'duplicate hint source')
            hints[r,h]=ps
    U=BOTH_R-1
    need(all(type(p) is int and 2<p<Q and certified(p) and sig(r,h)%p==0 and F.A%p and F.C%p
             for (r,h),ps in hints.items() for p in ps),'invalid or overlapping sigma hint')
    sat=sorted({p for ps in hints.values() for p in ps if p>U})
    need(sat==base['satellites'],'satellite support changed')
    out=verify(K,extras=hints,eu_min=Q,owner_cap=U,block_roughness=BOTH_R,satellites=sat)
    print('mass proof',out,flush=True)
    return out


def execute(workers):
    pinned('Budget75Q572.json',PIN,R,[1013173907])
    pinned('Budget75Q573Both.json',BOTH_PIN,BOTH_R,[646176364,1697759404])
    need(Q<Q0 and K_A*R<=K*BOTH_R<(K_A+1)*R,'wrong fractional scope')
    base,checked=inherited()
    partition=plans(checked,model(Q))
    needs=[(row['key'],lo,hi) for row in partition for lo,hi in row['gaps']]
    met=mass(base)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        tests=list(pool.map(check_gap,needs))
    return dict(Q=str(Q),K=str(K),K_A=str(K_A),base=Q546_PIN,cap=CAP,mass=met,
                partition=partition,tests=tests,total_primary=sum(row['result']['candidates'] for row in tests),
                total_tested=sum(row['result']['tested'] for row in tests))


def self_test():
    from copy import deepcopy
    p,closed=inherited();old=model(Q0)
    need(all(not row['gaps'] for row in plans(closed,old)),'identity coverage failed')
    for field,value,msg in (('key',[269,999,1],'key'),('power',99,'power'),('lower',R+1,'endpoints'),
                           ('upper',R,'endpoints'),('U',R,'endpoints')):
        bad=deepcopy(p);bad['tests'][0][field]=value
        try:validate_prior(bad,old)
        except ValueError as e:need(msg in str(e),'unexpected mutation error')
        else:raise ValueError('bad inherited row accepted: '+field)
    k=(269,7,1)
    row,=plans({k:(R+2,R+4)},{k:R+6})
    need(row['inherited']==(R+2,R+4) and row['gaps']==[(R,R+1),(R+5,R+6)],'two-sided coverage test')
    print('PASS wrong key/power/endpoints rejected and exact overlap checked')


if __name__=='__main__':
    need(__debug__,'frozen helpers require assertions')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=2)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--compare',type=Path)
    parser.add_argument('--self-test',action='store_true')
    args=parser.parse_args()
    if args.self_test:self_test();raise SystemExit(0)
    start=perf_counter();z=json.loads(json.dumps(execute(args.workers)))
    if args.compare:need(z==json.loads(args.compare.read_bytes()),'fractional receipt differs')
    if args.out:
        with args.out.open('x',encoding='ascii') as f:json.dump(z,f,indent=1);f.write('\n')
    print('COMPLETE',len(z['partition']),len(z['tests']),z['total_primary'],perf_counter()-start)
