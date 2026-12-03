"""Certify/exactly project an analytic price graft onto pinned h78 parent."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Check import owners
from Domain import E,O,registry,seed
from Emitter78 import HERE,HINTS,T,S
from Prefix import open_prefixes


def verify(receipt):
    raw=gzip.decompress((HERE/'Packets/H78Graft.json.gz').read_bytes())
    assert sha256(raw).hexdigest()==receipt['parent']=='41fee418f4b6ba8a97580c7e2a42ddda7b5fa494b4a046d6f1fa39e3ccfe5919'
    tree=json.loads(raw)['tree']
    prefs=sorted(open_prefixes(tree))
    marks=receipt['price_indices']
    assert sorted(set(marks))==marks and all(type(i) is int and 0<=i<len(prefs) for i in marks)
    assert tuple(receipt['hints'])==HINTS
    r=registry()
    def visit(t,pref,rows):
        if not pref:
            assert t==['open']
            # These owner hints are recomputed and authenticated as they divide
            # the actual demand; the leaf checker receives only exact divisors.
            _,_,D=E.state(rows)
            hs=sorted(p for p in set(O.primes(3000))|set(HINTS) if D%p==0)
            t[:]=['cost',[T,S],hs]
            return
        p,e=pref[0]; assert t[:2]==['split',p]
        visit(t[2][str(e)],pref[1:],rows)
    init=seed(78)
    saved=O.owner_registry
    O.owner_registry=lambda:r
    try:
        for i in marks:
            current=prefs[i]
            visit(tree,current,{**init,**dict(current)})
        counts=owners(78,tree,r)
    finally:
        O.owner_registry=saved
    open_=sorted(open_prefixes(tree))
    assert open_==[p for i,p in enumerate(prefs) if i not in marks]
    return dict(checked=len(marks),remaining=len(open_),closed_original_prefixes=[p for i,p in enumerate(prefs) if i in marks],open_prefixes=open_,operators=dict(counts))


if __name__=='__main__':
    assert __debug__
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('receipt',type=Path)
    a=cli.parse_args()
    print(json.dumps(verify(json.loads(a.receipt.read_bytes()))))
