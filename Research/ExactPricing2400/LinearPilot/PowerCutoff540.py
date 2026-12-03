"""Q540 transfer of K144 with primary moduli 49 and 121."""
import argparse,json,sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from math import gcd
from pathlib import Path
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from PowerCutoff544 import (F,R,BASE_R,BOTH_R,BOTH_PIN,PIN,pinned,windows,refined,
                            need,one,no_scan,P,S,prime,allowed_power)
from OwnerProfile142 import H,execute as mass_proof
from PowerResidueJoin import join_power

Q=10**540
K=10**144
CAP=100_000_000
POWER={(269,7,1):7,(269,11,1):11}
MASS_PIN='8989fddb0b51c0d74b01c813acbe6490e4f1069835ad612dec612ee5dcb44448'


def unit_projection(c,p):
    need(type(p) is int and p>2 and prime(p) and gcd(F.A,p)==1 and c==p,'invalid cyclic unit-power scope')
    m=p*p;phi=p*(p-1)
    rows=allowed_power(F.A,c,1,p)
    explicit=sorted({F.A*pow(pow(r,c,m),-1,m)%m for r in range(1,m) if r%p})
    need(gcd(phi,c)==p and len(rows)==p-1 and rows==explicit and all(y%p for y in rows),
         'cyclic image does not equal the direct unit projection')
    return rows


def work(task):
    key,U=task
    if key not in POWER:return one(task)
    ell,c,a=key;p=POWER[key]
    need(a==1 and ell==269,'wrong prime-power cofactor key')
    unit_projection(c,p)
    result=join_power(F.A,ell,a,c,R,U,p,cap=CAP)
    need(result['power_modulus']==p*p and sum(p*p in group for group in result['groups'])==1
         and result['excluded'] is True and result['candidates']<=CAP,'prime-power allocation not closed')
    print(key,R,U,result,flush=True)
    return dict(key=key,U=U,power=a,lower=R,upper=U,result=result)


def execute(workers):
    pinned('Budget75Q572.json',PIN,R,[1013173907])
    pinned('Budget75Q573Both.json',BOTH_PIN,BOTH_R,[646176364,1697759404])
    K_A=K*BOTH_R//R
    need(K_A*R<=K*BOTH_R<(K_A+1)*R,'opposite-block correction')
    for index,base,z,quot in ((269,P,F.A,S),(103,S,F.C,1)):
        need(prime(index) and z%2 and z%index and z*quot*(base-1)==base**index-1,'uncertified cyclotomic progression')
    raw=(H/'Budget144Q540Mass.json').read_bytes().replace(b'\r\n',b'\n')
    need(sha256(raw).hexdigest()==MASS_PIN,'changed K144 mass receipt')
    mass=mass_proof(K,Q)
    need(mass==json.loads(raw),'K144 replay mismatch')
    print('mass proof',mass['mass'],flush=True)
    F.R=BASE_R;windows.cache_clear()
    need(not any(key[0]==103 for key in windows(K,Q)),'nonempty historical C census')
    F.R=R;windows.cache_clear()
    A,trace=refined(K_A,Q,no_scan,ell_only=269)
    need(not trace and POWER.keys()<=A.keys(),'missing primary bin or new odd fallback')
    with ProcessPoolExecutor(max_workers=workers) as pool:
        tests=list(pool.map(work,sorted(A.items())))
    return dict(Q=str(Q),K=str(K),K_A=str(K_A),A_R=R,C_R_for_mass=BOTH_R,C_R_for_census=BASE_R,
                base=PIN,both=BOTH_PIN,mass_pin=MASS_PIN,mass=mass,tests=tests,
                allowed={str(p*p):unit_projection(p,p) for p in POWER.values()},refinements=trace)


def controls():
    for p in (7,11):
        rows=unit_projection(p,p)
        need(0 not in rows and p not in rows and len(rows)==p-1,'nonunit or count regression')
        need({r%(p*p) for r in allowed_power(F.A,p,1,p,3)}==set(rows),'prime-cube projection changed')
        print(p*p,rows)
    for c,p in ((11,7),(7,9)):
        try:unit_projection(c,p)
        except ValueError:pass
        else:raise ValueError('invalid cyclic requirement accepted')
    print('PASS cyclic projection controls')


if __name__=='__main__':
    need(__debug__,'frozen helpers require assertions')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=2)
    ap.add_argument('--out',type=Path)
    ap.add_argument('--compare',type=Path)
    ap.add_argument('--self-test',action='store_true')
    a=ap.parse_args()
    if a.self_test:controls();raise SystemExit(0)
    t=perf_counter();result=json.loads(json.dumps(execute(a.workers)))
    if a.compare:need(result==json.loads(a.compare.read_bytes()),'Q540 receipt differs')
    if a.out:
        with a.out.open('x',encoding='ascii') as f:json.dump(result,f,indent=1);f.write('\n')
    print('COMPLETE',len(result['tests']),sum(x['result']['candidates'] for x in result['tests']),perf_counter()-t)
