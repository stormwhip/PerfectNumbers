"""Cold replay fixed exact forced-prime children without claiming their parent."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Split import SPLITS, children, REPLAY
from Scope import HERE, cases, V

W = HERE / 'Work'
P = HERE / 'SplitClosed.json.gz'


def pack(prior, tags, out, only=(), path=P):
    base = {name:(s,d) for name,s,d in cases()}
    rows = prior['rows'].copy()
    pool = prior['ecpp'].copy()
    if tags:
        pool.update(json.loads((W/'HistoricalRegistry.json').read_bytes()))
    reg,used = REPLAY['registries'](pool)
    old = {name.split('D')[0] for name in rows}
    selected = (set(only) or set(SPLITS)) | old if tags else old
    stats = {}
    for name in sorted(selected):
        s,d=base[name]
        for child,ss in children(name,s,reg):
            candidates = [rows[child]] if child in rows else []
            for tag in tags:
                fn=W/f'{child}.{tag}.v22'
                if fn.is_file():
                    tree=fn.read_text()
                    if 'open' not in tree.splitlines():candidates.append(tree)
            for t in sorted(candidates,key=len):
                try:r=V.verify_summary(ss,t,registry=reg,depth_limit=255-d,collect_open=False)
                except ValueError:
                    if rows.get(child)==t:raise
                    continue
                if r.proved and r.open_leaves==0:
                    rows[child]=t
                    stats[child]=[r.closed_leaves,sha256(t.encode()).hexdigest()]
                    break
    assert set(rows)==set(stats)
    assert set(prior['rows'])<=set(rows)
    if out and rows:
        path.write_bytes(gzip.compress(json.dumps({'rows':rows,'ecpp':{k:pool[k] for k in sorted(used)}},separators=(',',':')).encode(),mtime=0))
    return stats


if __name__ == '__main__':
    assert __debug__ and REPLAY['replay_bans']()['whole_h6_forbids']==5
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('tags',nargs='*')
    cli.add_argument('--promote',action='store_true')
    cli.add_argument('--case',action='append',default=[])
    cli.add_argument('--packet',type=Path,default=P)
    a=cli.parse_args()
    prior=json.loads(gzip.decompress(a.packet.read_bytes())) if a.packet.exists() else {'rows':{},'ecpp':{}}
    print(json.dumps(pack(prior,a.tags,a.promote,a.case,a.packet),sort_keys=True))
