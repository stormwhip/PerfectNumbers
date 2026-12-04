"""Cold replay 401-root exact partitions under t=18, f=22, e=4, h=1."""
import argparse,gzip,json,sys
from collections import defaultdict
from functools import cache
from hashlib import sha256
from math import gcd,prod
from pathlib import Path
from runpy import run_path

H=Path(__file__).resolve().parent
high=run_path(str(H.parent/'High/Replay.py'))
C=high['Compose']
prime64,certify_ecpp=high['prime64'],high['certify_ecpp']
S,Q,B=high['S'],high['Q'],high['B']
U,Z=27075685837,401
PREFIX=[(19,18),(Q,18),(S,22),(28843,4),(1725966669365401,1)]
small=run_path(str(H.parents[2]/'Small/Replay.py'))


def load(path,rows):
    raw=path.read_bytes()
    a=json.loads(gzip.decompress(raw))
    assert set(a)=={'roots','edges','bad','head','ec','pock'}
    assert not a['ec'].keys()&a['pock'].keys()
    @cache
    def prime(q):
        assert type(q) is int and q>=2
        if q<2**64:return prime64(q)
        label=str(q)
        if label in a['ec']:return certify_ecpp(q,a['ec'][label])
        r=1;seen=set()
        for p,e,w in a['pock'][label]:
            assert 1<p<q and 0<e<=q.bit_length() and 1<w<q and p not in seen
            assert prime(p) and pow(w,q-1,q)==1 and gcd(pow(w,(q-1)//p,q)-1,q)==1
            seen.add(p);r*=p**e
        assert (q-1)%r==0 and r*r>q
        return True
    # The preceding high.base() certifies Q from the pinned registry.
    assert all(p==Q or prime(p) for p,_ in rows)
    roots,edges,head,bad=(a[k] for k in ('roots','edges','head','bad'))
    s=C.State(rows,absent=bad)
    assert s.fixed_euler and not s.conflict and s.bad==tuple(bad)
    assert all(prime(q) and s.D%q==0 for q in roots)
    assert len(set(bad))==len(bad) and not set(bad)&{2,*s.rows,*roots}
    ab=small['abundancy']
    abundance=prod(ab(p,e) for p,e in rows)*prod(ab(p,j+j%2) for p in roots if (j:=C.valuation(s.D,p)))
    assert all(prime(q) and abundance*ab(q,2)>2 for q in bad)
    C.validate_forest(s,roots,edges,head,prime)
    return s,roots,edges,head,sha256(raw).hexdigest()


def screens(s,roots,edges,head):
    """For the designated root, evaluate that actual exponent, not its minimum."""
    assert Z in roots and s.fixed_euler
    f=C.Forest(s,roots,edges,head)
    weight=f.base*prod(f.node(p,a,0) for p,a in f.c.items() if p!=Z)
    def compose(j):
        output=C.sig_odd(Z,j)
        return weight*Z**j*C.nonsupport(output,f.U)*prod(
            f.node(p,C.valuation(output,p),0) for p in f.kids[Z] if output%p==0)

    # Separate arithmetic: no head cap and no calls to Compose pricing.
    bases=dict(s.rows)
    ledger=prod(bases)*s.D*prod(q for q,_ in edges)
    bad=prod(s.bad)
    kids=defaultdict(list)
    for p,q in edges:kids[q].append(p)
    def v(n,p):
        j=0
        while n%p==0:n//=p;j+=1
        return j
    def evaluate(p,j,pp):
        output=(p*pp-1)//(p-1)
        if gcd(output,bad)!=1:return B+1
        tail=output
        while (g:=gcd(tail,ledger))!=1:tail//=g
        return min(B+1,pp*tail*prod(cell(q,v(output,q)) for q in kids[p] if output%q==0))
    @cache
    def cell(p,need):
        best=B+1;j=need+need%2; pp=p**j
        while pp<best:
            best=min(best,evaluate(p,j,pp))
            pp*=p*p;j+=2
        return best
    fixed=s.X*(s.D//prod(p**v(s.D,p) for p in roots))
    independent=fixed*prod(cell(p,v(s.D,p)) for p in roots if p!=Z)
    # Raw monotone tail accounts only for the original fixed product, with
    # the already-paid one-or-more copies of 401 removed before replacing it.
    assert v(s.D,Z)==f.c[Z]
    bare=s.X*(s.D//Z**v(s.D,Z))
    j=f.c[Z]+f.c[Z]%2;weak=[];live=[]
    while bare*Z**j<=B:
        if C.permitted(Z,j,s.bad):
            assert gcd(((Z**(j+1)-1)//(Z-1)),bad)==1
            live.append(j)
            if min(compose(j),independent*evaluate(Z,j,Z**j))<=B:weak.append(j)
        j+=2
    return live,j,weak


def verify(k,only=None,screen=False):
    assert __debug__ and k in (16,28)
    fdata=high['axis'](*high['base']())
    assert 4 in high['branches'](22,fdata)[0] and 1 in high['fourth'](22,4,fdata)[0]
    live,_,p=high['fifth'](22,4,1,fdata)
    assert p==U and k in live
    rows=[*PREFIX,(U,k)]
    s,roots,edges,head,digest=load(H/f'K{k}Parent.json.gz',rows)
    _,tail,weak=screens(s,roots,edges,head)
    covered=[]
    for j in weak if not screen else ():
        packet=H/f'K{k}J{j}.json.gz'
        if only not in (None,j) or not packet.exists():continue
        x,r,o,d,tag=load(packet,[*rows,(Z,j)])
        # Fully supplied exact rows cannot get another unit from an
        # unlisted component. This is a ban on output, not on presence.
        saturated=tuple(p for p,a in x.rows.items() if C.valuation(x.S,p)==a)
        x.bad=(*x.bad,*saturated)
        assert C.Forest(x,r,o,d).lower()[0]>B and small['independent_forest'](x,r,o)>B
        covered.append(j)
        print(json.dumps(dict(t=18,f=22,e=4,h=1,k=k,prime=Z,j=j,sha256=tag,status='PROVED')))
    if only is not None:assert covered==[only]
    remaining=sorted(set(weak)-set(covered))
    return dict(t=18,f=22,e=4,h=1,k=k,prime=Z,strict_raw_tail=tail,screen_sha256=digest,
                screen_remaining=weak,closed_exact=covered,remaining=remaining,
                status='OPEN' if remaining else 'PROVED',whole_k=not remaining)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('k',type=int,choices=(16,28));a.add_argument('--only',type=int);a.add_argument('--screen',action='store_true')
    x=a.parse_args();print(json.dumps(verify(x.k,x.only,x.screen)),flush=True)
