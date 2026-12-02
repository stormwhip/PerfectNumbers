"""Independent Q542 transfer with full K142 replay and modulo-121 CRT."""
import argparse,json,sys
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from pathlib import Path
from time import perf_counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
from PowerCutoff544 import F,R,BASE_R,BOTH_R,BOTH_PIN,PIN,pinned,windows,refined,need,one,no_scan,P,S,prime,allowed_power
from OwnerProfile142 import H,Q,K,execute as mass_proof

MASS_PIN='5d46b6ab66b532e2f35e81f953b00429fc1003891d8cbfd87098f12fa729678b'


def execute(workers):
    pinned('Budget75Q572.json',PIN,R,[1013173907])
    pinned('Budget75Q573Both.json',BOTH_PIN,BOTH_R,[646176364,1697759404])
    K_A=K*BOTH_R//R
    need(K_A*R<=K*BOTH_R<(K_A+1)*R,'opposite block correction')
    for l,p,z,t in ((269,P,F.A,S),(103,S,F.C,1)):
        need(prime(l) and z%2 and z%l and z*t*(p-1)==p**l-1,'uncertified cyclotomic progression')
    raw=(H/'Budget142Q542Mass.json').read_bytes().replace(b'\r\n',b'\n')
    need(sha256(raw).hexdigest()==MASS_PIN,'changed K142 mass receipt')
    mass=mass_proof(K,Q)
    need(mass==json.loads(raw),'K142 replay mismatch')
    print('mass proof',mass['mass'],flush=True)
    F.R=BASE_R;windows.cache_clear()
    need(not any(key[0]==103 for key in windows(K,Q)),'nonempty historical C census')
    F.R=R;windows.cache_clear()
    A,trace=refined(K_A,Q,no_scan,ell_only=269)
    need(not trace and (269,11,1) in A,'missing prime-power bin or new odd fallback')
    with ProcessPoolExecutor(max_workers=workers) as pool:
        tests=list(pool.map(one,sorted(A.items())))
    return dict(Q=str(Q),K=str(K),K_A=str(K_A),A_R=R,C_R_for_mass=BOTH_R,C_R_for_census=BASE_R,
                base=PIN,both=BOTH_PIN,mass_pin=MASS_PIN,mass=mass,tests=tests,modulus=121,
                allowed=allowed_power(F.A,11,1,11),refinements=trace)


if __name__=='__main__':
    need(__debug__,'frozen helpers require assertions')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workers',type=int,default=2)
    p.add_argument('--out',type=Path)
    p.add_argument('--compare',type=Path)
    a=p.parse_args();t=perf_counter();z=json.loads(json.dumps(execute(a.workers)))
    if a.compare:need(z==json.loads(a.compare.read_bytes()),'Q542 receipt differs')
    if a.out:
        with a.out.open('x',encoding='ascii') as f:json.dump(z,f,indent=1);f.write('\n')
    print('COMPLETE',len(z['tests']),sum(x['result']['candidates'] for x in z['tests']),perf_counter()-t)
