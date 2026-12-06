"""Strictly verify A22 fourfold-square forest proofs, without discovery code."""
import json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;P=HERE.parents[1];R=P.parent;A=P/'Continuation/A'
sys.path[:0]=[str(R/'AstraFinalAfternoon2400/Overnight7ThirtyFour'),str(R/'ProofTreeV22')]
from Recheck import C,exact_absence_bound
from BigPrime import PrimeRegistry
B=10**2400
S=[2,6,22,47,2]; SC=S+[61,2,97,2,3169]; BANS=(5,7)

def verify(packet):
    assert __debug__
    z=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B',str(A/'H6Parent.py'),'22','2']))
    assert z['scope']==S and 5 in z['bans']
    # Recompute the anchor-22 local abundance ban on 7 (distinct from x2's).
    from fractions import Fraction
    from math import prod
    rs=dict(z['rows']);support={3,13,37,43,61};raw=prod(C.sigma(r,k) for r,k in rs.items());x=prod(r**k for r,k in rs.items())
    from math import gcd
    d=raw//gcd(raw,x)
    assert all(d%q==0 and C.pc.prime64(q) for q in support)
    assert min(Fraction(raw,x)*prod(Fraction(C.sigma(q,k),q**k) for q in (support|{7}) for k in (1 if t==q else 2,)) for t in (None,13,37,61))>2
    assert C.sigma(47,2)==37*61 and C.sigma(61,2)==3*13*97 and C.sigma(97,2)==3*3169
    reg=PrimeRegistry(packet['ecpp']); rows0=list(rs.items())+[(61,2),(97,2)];out=[];subjects=set()
    for z in packet['proofs']:
        e=z['height']; assert e%2==0 and e>0
        rows=rows0+[(3169,e)];desc=z.get('descendants',[])
        for q,h in desc:
            bef=C.State(rows,absent=BANS)
            assert q not in bef.rows and bef.D%q==0 and h>0
            assert (h%2==0 or (q%4==h%4==1 and all(j%2==0 for _,j in rows)))
            rows.append((q,h)) # fixed-owner primality is also authenticated by the exact split receipt
        st=C.State(rows,absent=BANS); assert set(st.bad)==set(BANS)
        f=z['forest']; rs,os,hd=(f[k] for k in ('roots','owners','head')); assert 1<=hd<=1024
        subjects.update(q for q in rs+[q for q,_ in os] if q>=2**64)
        C.validate_forest(st,rs,os,hd,reg)
        a=C.Forest(st,rs,os,hd).lower()[0];b=exact_absence_bound(rows,rs,os,hd,st.bad,B)
        assert a==b and a>B and len(str(a))-1==z['floor']
        out.append(dict(scope=SC+[e]+[t for pair in desc for t in pair],closed=True,floor=z['floor'],roots=len(rs),owners=len(os)))
    assert subjects==set(map(int,packet['ecpp'])) and out and len({tuple(z['scope']) for z in out})==len(out)
    return dict(scope=SC,results=out)

if __name__=='__main__':
    fn='A22ForestNested.json' if sys.argv[1:]==['--nested'] else 'A22Forest.json'
    print(json.dumps(verify(json.loads((HERE/fn).read_bytes())),sort_keys=True))
