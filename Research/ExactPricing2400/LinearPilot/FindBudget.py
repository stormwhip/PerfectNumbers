"""Discovery wrapper: factor outputs only when a bounded scan hits a roadblock."""
import argparse,json
from time import perf_counter

from SmallBudget import H, T, prime, sig, verify
from sympy import factorint


def find(K,extras,trial=10000,maximum=40):
    t=perf_counter();attempt=0
    while attempt<maximum:
        attempt+=1
        try:
            result=verify(K,300000,trial,extras)
            print('PASS',result,'total',perf_counter()-t,flush=True)
            return True
        except ArithmeticError as e:
            _,known,_,_ = e.args[0]
            print('open',K,attempt,known,'time',perf_counter()-t,flush=True)
            added=0
            for r,a in known.items():
                nn={int(p) for p in factorint(sig(r,a),limit=300000) if trial<p<=T and prime(int(p))}
                old=set(extras.get((r,a),[]))
                if nn-old:
                    extras[r,a]=sorted(old|nn);added+=len(nn-old)
            if not added:return False
    return False


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('K',nargs='*',type=int,default=[62,63,64,65,66,67,68,69,70])
    ap.add_argument('--trial',type=int,default=150000)
    ap.add_argument('--out',default=H/'SmallFactors.json',type=type(H))
    a=ap.parse_args(); extras={}
    if a.out.exists(): extras={(r,h):v for r,h,v in json.loads(a.out.read_bytes())}
    for k in a.K:
        got=find(10**k,extras,a.trial)
        a.out.write_text(json.dumps([[r,a,x] for (r,a),x in sorted(extras.items())],indent=1)+'\n',encoding='ascii')
        if not got:break
