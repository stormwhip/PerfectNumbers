"""Canonical Deep3 receipt. Compile historical Range.cpp yourself, or use --quick only after full roughness replay."""
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from collections import Counter
from pathlib import Path
from subprocess import run
import TwoLevels as z, DeepPrefix as d
if not __debug__:raise RuntimeError('Run without -O')
K=3_000_000_000;R=2+1714*K;L=30000

def verify(exe=None):
    if exe is not None:
        v=run([str(Path(exe).resolve()),'3','857',str(K)],text=True,check=True,capture_output=True)
        assert v.stdout.strip()=='PASS 3 857 3000000000 5142000000001 145815020'
    assert z.primitive()==(5915,2526)
    # Independent of floating point and of all exploratory transfer experiments.
    M,O,own,n=z.tree(L);assert (len(own),n)==(653,29)
    assert z.isqrt(z.A)**2<z.A and all(v>=1 for v in M) and len(M)==len(O)==857
    ext_surv=[];int_surv=[]
    for s in range(680,857):
        y=3**s;q=min(z.lower_euler(y,1),z.lower_euler(y,2)); k=856-s;den=max(z.W,q)*(z.W//y+4)
        if z.ext(q,s,R,O):ext_surv.append(s)
        for i in range(k+1):
            u=z.X*q*M[k-i];rr=R**(2*i)
            if u*max(z.A*R,rr)<=z.B and 2*u*q*rr<=3*z.B and u*q*y*max(z.A,rr)<=z.B*den:
                int_surv.append(s);break
    assert ext_surv==list(range(731,857)) and int_surv==list(range(720,857))
    d.tariff=lambda:M
    H=d.bound(720,R);assert H==8185
    rows=d.scan(720,R,H);assert rows==Counter({'Fermat':138,'no-order':94,'subgroups':4})
    print('verified roughness' if exe else 'conditional on replayed roughness',R,'owned',len(own),'depth2',n,'external open 731..856','internal open 721..856','E3 closed 680..720',flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser();g=ap.add_mutually_exclusive_group(required=True);g.add_argument('--quick',action='store_true');g.add_argument('--range-exe');a=ap.parse_args();verify(a.range_exe)
