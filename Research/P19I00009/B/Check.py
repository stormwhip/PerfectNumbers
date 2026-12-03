"""Replay exact f=12 partial or complete packets; OPEN is never closure."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
import json
from math import prod
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Domain import E, O, R, heights, registry, seed
from Linear import cost


def native_seed(rows):
    return 'V22SEED1\nbound 2400\n'+''.join(f'exact {p} {e}\n' for p,e in sorted(rows.items()))


def owners(h, tree, prime):
    counts=Counter()
    def visit(rows,t):
        assert isinstance(t,list) and t and E.state(rows) is not None
        X,out,D=E.state(rows)
        tag,*args=t
        counts[tag]+=1
        if tag=='open':
            assert not args
        elif tag=='split':
            p,children=args
            assert type(p) is int and p not in rows and prime(p) and D%p==0
            es=E.split(rows,p)
            assert children.keys()=={str(e) for e in es}
            for e in es:
                visit({**rows,p:e},children[str(e)])
        elif tag=='stock':
            text,=args
            assert type(text) is str and len(text)<=1_500_000
            summary=R.Verify.verify_summary(native_seed(rows),text,registry=prime,collect_open=False)
            assert summary.proved
            counts['stock_closed_leaves']+=summary.closed_leaves
        elif tag=='odd':
            ps,=args
            assert len(set(ps))==len(ps) and all(type(p) is int and p not in rows and prime(p) and R.C.valuation(D,p)%2 for p in ps)
            eu=1 if any(e%2 for e in rows.values()) else max([1,*[p for p in ps if p%4==1]])
            assert X*D*prod(ps)>R.B*eu
        elif tag=='cost':
            ts,hs=args
            assert ts and len(set(ts))==len(ts) and all(type(p) is int and p in rows and p>(R.B//X).bit_length()+1 and R.C.valuation(out,p)<rows[p] for p in ts)
            assert all(type(p) is int and prime(p) and p not in rows and D%p==0 for p in hs)
            z=cost(rows,tuple(ts),hs)
            assert z is not None and min(z[:2])>R.B
        else:
            raise ValueError(f'unknown certificate tag {tag}')
    save=O.owner_registry
    O.owner_registry=lambda:prime
    try:
        visit(seed(h),tree)
    finally:
        O.owner_registry=save
    return counts


def check(path,prime,stock_height=None,abundance_bans=False):
    raw=path.read_bytes()
    if path.suffix=='.gz':
        raw=gzip.decompress(raw)
    raw=raw.replace(b'\r\n',b'\n')
    digest=sha256(raw).hexdigest()
    if stock_height is None:
        d=json.loads(raw)
        h=d['h'];c=owners(h,d['tree'],prime)
        open_=c['open']
        return dict(h=h,type='owners',status='OPEN' if open_ else 'PROVED',open=open_,operators=dict(c),sha256=digest)
    h=stock_height
    assert h in heights()
    bans=[]
    if abundance_bans:
        from Abundance import guards
        bans=guards(h)
        assert bans
    text=R.seed(12,h)+''.join(f'ban {p}\n' for p in bans)
    z=R.Verify.verify_summary(text,raw.decode('ascii'),registry=prime,collect_open=False)
    assert z.proved==(z.open_leaves==0)
    return dict(h=h,type='v22',status='PROVED' if z.proved else 'OPEN',open=z.open_leaves,closed=z.closed_leaves,operators=z.operators,bans=bans,sha256=digest)


if __name__=='__main__':
    assert __debug__
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--registry',type=Path,action='append',default=[])
    cli.add_argument('--stock-height',type=int)
    cli.add_argument('--abundance-bans',action='store_true')
    cli.add_argument('paths',type=Path,nargs='+')
    args=cli.parse_args()
    reg=registry(tuple(args.registry))
    for p in args.paths:
        print(json.dumps(check(p,reg,args.stock_height,args.abundance_bans),sort_keys=True),flush=True)
