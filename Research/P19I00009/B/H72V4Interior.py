"""Exact interior unnamed linear Euler windows in the h72 primary4 Q2 child."""
from collections import Counter
from hashlib import sha256
from itertools import product
from math import gcd,lcm
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import R
from H72V4Free import compute as base
from Linear import crt,divisors


def compute(limit=300, *, state=None):
    assert __debug__ and 0<=limit<=300
    targets,gaps,raw,F,blocks=base(carrier=True,state=state)
    pw=[[p**a for a in range(g+1)] for p,g in zip(targets,gaps)]
    gp=[[(a,pw[b][a]) for a in range(g+1)] for b,g in enumerate(gaps)]
    raw_num,raw_den=raw.as_integer_ratio(); extrows=[]
    stats=[Counter() for _ in blocks]
    for j,v,w in product(*gp):
        ids=(j[0],v[0],w[0]); M=j[1]*v[1]*w[1];low=max(5,2*M-1)
        cap=R.B*raw_den*M*M//raw_num
        if low>cap:continue
        for b,((p,d,Z),f) in enumerate(blocks):
            s=stats[b];s['raw_coordinates']+=1
            assert d in (13,73)
            # No ordinary parity top-up from q's own block required; keep the
            # other block and named inputs. q is already paid once in D.
            # For q|Z at valuation 1 this does not add a q cap independent of Z.
            for q in divisors(d)[1:]:
                if q%4==1 and Z%q==0 and Z%(q*q)!=0 and (q+1)%M==0 and low<=q<=cap:
                    extrows.append((b,ids,q,q,1,1));s['exceptional_prime']+=1
            A=lcm(4,d);L=lcm(M,A)
            qr=crt(-1,M,1,A);cr=crt(-Z,M,Z,A)
            if qr is None or cr is None:continue
            q0=qr+max(0,(low-qr+L-1)//L)*L
            c0=cr or L
            qmax=min(cap,Z//c0)
            if q0>qmax:continue
            n=(qmax-q0)//L+1
            cmax=Z//q0;cmin=(Z+qmax-1)//qmax
            c0+=max(0,(cmin-c0+L-1)//L)*L
            if c0>cmax:continue
            m=(cmax-c0)//L+1
            s['positive_windows']+=1
            if min(n,m)<=limit:
                s['finite_windows']+=1;s['divisions']+=min(n,m)
                if n<=m:
                    hits=[q for q in range(q0,qmax+1,L) if Z%q==0 and Z%(q*q)!=0]
                else:
                    hits=[Z//c for c in range(c0,cmax+1,L) if Z%c==0 and c%(Z//c)!=0 and q0<=Z//c<=qmax]
                if not hits:continue
                s['finite_hits']+=len(hits)
            extrows.append((b,ids,q0,qmax,n,m))
    normalized=json.dumps(extrows,separators=(',',':')).encode()
    return {'gaps':gaps,'blocks':[dict(index=val[0][1],**s) for val,s in zip(blocks,stats)],
            'interior_open':len(extrows),'windows_sha256':sha256(normalized).hexdigest(),'rows':extrows}

if __name__=='__main__':
    a=compute()
    if '--windows' not in sys.argv:a.pop('rows')
    print(json.dumps(a),flush=True)
