"""Exact C terminal: chart every possible Euler valuation and high exponents."""
import json,gzip,sys
from pathlib import Path
from math import gcd
HERE=Path(__file__).resolve().parent;sys.path[:0]=[str(HERE),str(HERE.parent)]
from Internal import B,get
from SmallRoots import table

def run(disc):
    p,X,D=get(96);L=X*D;answers=[]
    # m=p^j controls order2; q in D is 1 mod 4*97.
    m=p**28;k=388;M=k*m;rho=1+k*((-2)*pow(k,-1,m)%m);path=HERE/'C96_E28.json.gz'
    b=table(D,M,rho,None if disc else json.loads(gzip.decompress(path.read_bytes())))
    if disc:path.write_bytes(gzip.compress(json.dumps(b,separators=(',',':')).encode(),mtime=0))
    for j in range(96):
        m=p**j;Q=max(5,2*m-1);outside=j>=28
        caps=[]
        for a in range(1,5100,4):
            if Q**a>B:break
            # v_p(sigma(q^a))=j for j>0, no index shifts (a+1<p). For j=0 skip emitting price.
            # v3(sigma(q^a))<=12 in N, may come from any compatible order.
            P=3**12*m if j else B
            # q≥Q; interior v_q(D)<=floor(log_Q D), cannot exceed a. Exterior c=0.
            c=0 if outside else min(a,next(z for z in range(1,5100) if Q**z>D)-1)
            if L*Q**(a-c)>B or L*Q**(2*a-c)>2*B*P:continue
            caps.append(a)
        answers.append(max(caps,default=0))
    print('Euler C j28 internal empty:',len(b),'windows;',[(v,answers.index(v)) for v in dict.fromkeys(answers)][:40]);print('max possible alpha by j',answers)
if __name__=='__main__':run('--discover' in sys.argv)
