"""Exact cheap abundance exclusions on the residual omitted Euler near band."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import NearOriginMultiplicity as parent
n=parent.n
FINAL_DIGEST='8212722e1d015b12f82a15333ddeeb9228d54bee242cb06c4a227644297befb5'


def previous(eligible):
    earlier=parent.previous(eligible)
    if sha256(parent.FILE.read_bytes()).hexdigest()!=FINAL_DIGEST:
        raise ValueError('preceding multiplicity packet digest differs')
    last=set(map(int,parent.baseline.data(parent.FILE)))
    if len(last)!=1365 or not last<=eligible.keys() or earlier&last:
        raise ValueError('preceding multiplicity packet has malformed coverage')
    return earlier|last


def claim(q, ps):
    # Only the fixed X and q^5 contribute their actual abundancy. Every
    # named source divides their combined odd output and is ordinary.
    x=n.X*q**5
    sig=(n.D*n.S)*n.sig(q)
    product=Fraction(sig,x)
    checked=set()
    if len(ps)>128:
        raise ValueError('oversized abundance witness')
    for r in ps:
        if type(r) is not int or not 2<r<2**64 or r in checked or (n.X*q)%r==0 or not n.prime(r) or sig%r:
            raise ValueError(f'invalid or duplicate necessary support {r}')
        checked.add(r)
        a=n.value(sig,r)
        a+=a%2
        p=r**a
        product*=Fraction((r*p-1)//(r-1),p)
    return product>2


def verify(path):
    eligible=n.scope()
    prior=previous(eligible)
    hit=Counter()
    data=json.loads(path.read_bytes(),object_pairs_hook=n.unique_object)
    for k,v in data.items():
        q=int(k)
        if str(q)!=k or q not in eligible or q in prior or not claim(q,v):
            raise ValueError(f'invalid or non-new abundance witness: {q}')
        hit[eligible[q]]+=1
    return {'new':sum(hit.values()),'left':len(eligible)-len(prior)-sum(hit.values()),
            'byActualReturn':{f'{i},{j}':x for (i,j),x in sorted(hit.items())}}


def discover():
    eligible=n.scope()
    prior=previous(eligible)
    primes=[r for r in range(3,10000,2) if n.prime(r) and n.X%r and n.BANS%r]
    out={}
    for q in eligible.keys()-prior:
        ps=[r for r in primes if r!=q and n.sig(q)%r==0]
        if claim(q,ps):
            # Minimize forensic/audit list, not the discovery time.
            for p in reversed(ps.copy()):
                sub=[r for r in ps if r!=p]
                if claim(q,sub):
                    ps=sub
            out[str(q)]=ps
    return dict(sorted(out.items(),key=lambda t:int(t[0])))


if __name__=='__main__':
    path=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'NearOriginAbundance.json'
    if len(sys.argv)>2 and sys.argv[2]=='--discover':
        path.write_text(json.dumps(discover(),indent=2)+'\n',encoding='ascii')
    print(json.dumps(verify(path),sort_keys=True))
