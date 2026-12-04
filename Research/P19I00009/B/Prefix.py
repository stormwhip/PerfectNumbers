"""Recompute the live owner-height prefixes of a verified owner cover."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Check import owners
from Domain import BASE, registry


def open_prefixes(tree, prefix=()):
    tag,*args=tree
    if tag=='open':
        yield prefix
    elif tag=='split':
        p,children=args
        for e,t in children.items():
            yield from open_prefixes(t,(*prefix,(p,int(e))))


if __name__=='__main__':
    assert __debug__
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('packet',type=Path)
    args=cli.parse_args()
    raw=args.packet.read_bytes()
    if args.packet.suffix=='.gz':
        raw=gzip.decompress(raw)
    raw=raw.replace(b'\r\n',b'\n')
    packet=json.loads(raw)
    h=packet['h']
    cert=packet['tree']
    stats=owners(h,cert,registry())
    prefs=sorted(open_prefixes(cert))
    assert len(prefs)==stats['open']
    top=BASE[1]
    ceiling=None if any(top not in dict(p) for p in prefs) else max((dict(p)[top] for p in prefs),default=0)
    print(json.dumps(dict(h=h,open_prefixes=prefs,top_owner_prime=top,top_owner_ceiling=ceiling,sha256=sha256(raw).hexdigest())))
