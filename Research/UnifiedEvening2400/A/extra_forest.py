"""Add each new exact base to the audited fifth forest; promote fresh D-roots."""
import gzip,json,sys
from pathlib import Path
here=Path(__file__).resolve().parent
old=here.parents[1]/'AstraFinalAfternoon2400'/'Overnight19222'
sys.path.insert(0,str(old));import CheckBounds19222 as ck
packet=json.loads(gzip.decompress((old/'Overnight19222.json.gz').read_bytes()))
from functools import cache
from hashlib import sha256
assert sha256((old/'Overnight19222.json.gz').read_bytes()).hexdigest()=='11caf3a22e894ddd669cd454fa8b1f3aa0e864894bd48ba17dd2760e49dd831b'
import VerifyBounds19222 as vb
@cache
def prime(z):
    n=z
    if n>=2**64:
        for step in packet['ecpp'][str(n)]:
            assert step[0]==n
            n=ck.pc.level(*step)
    assert ck.pc.prime64(n)
    return True
def transfer(br,extra):
    P=[tuple(z) for z in br['prefix']]+extra;fixed=dict(P)
    X,A,S,D=ck.state(P);orig={int(a):int(b) for a,b in br['owners']};nodes=set(map(int,br['roots']))|set(orig);K=sorted(q for q in nodes if q not in fixed and D%q==0);active=set(K);out={}
    while True:
        new={q:p for q,p in orig.items() if p in active and q not in active and q not in fixed};
        if not new:break
        active.update(new);out.update(new)
    head=int(br['head']);s=vb.C.State(tuple(P));assert all(prime(q) for q in fixed)
    edges=list(out.items());vb.C.validate_forest(s,K,edges,head,prime)
    b=ck.lower_bound(P,K,out,head,packet['ecpp'])
    alt=vb.exact_leaf(P,K,edges,head)
    assert b==alt,(ck.floor10(b),ck.floor10(alt))
    return b
if __name__=='__main__':
    br=packet['branches'][-1];assert br['prefix'][-1][1]==10 and br['prefix'][2][1]==22
    for p in (3,5,7,11,13):
        b=transfer(br,[(p,222)]);print(p,ck.floor10(b),b>ck.B,flush=True)
