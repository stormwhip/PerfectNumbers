"""Verify the complete three-cell alpha161 stock complement of the pinned census."""
import argparse
from functools import cache
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import tempfile

HERE=Path(__file__).resolve().parent
V=HERE.parents[1]/'ProofTreeV22'
sys.path.insert(0,str(V))
from Verify import verify_summary
from BigPrime import load_registry
from Euler36Lower import BAN,P

CENSUS_SHA='14ffd10024a2a746ebd7270f4132184c41774b911cf774d449152777fac71e82'
REQUESTED={(102,161,1597),(102,161,4789),(108,161,1597)}


def label(h,a,q): return f'H{h}A{a}Q{q}'


def seed(h,a,q):
    return 'V22SEED1\nbound 2400\n'+''.join(f'exact {p} {e}\n' for p,e in ((3,6),(1093,2),(P,h),(q,a)))+''.join(f'ban {p}\n' for p in BAN)


@cache
def history():
    raw=(HERE.parent/'Euler36165Scout'/'Census.json').read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()==CENSUS_SHA
    rows=[a for a in json.loads(raw) if a['alpha']==161]
    assert [len(a['scalar']) for a in rows]==[1,0] and all(not a['historical-fermat'] for a in rows)
    h={(a['h'],a['alpha']):a['open'] for a in rows}
    assert h=={(102,161):[1597,4789],(108,161):[1597]}
    return h


def target(hist):
    assert REQUESTED=={(h,a,q) for (h,a),qs in hist.items() for q in qs}
    return REQUESTED


def main():
    assert __debug__
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--prepare',action='store_true')
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    assert not (a.prepare and a.write)
    wanted=target(history())
    if a.prepare:
        for coord in sorted(wanted):
            (HERE/'Work'/(label(*coord)+'.seed')).write_text(seed(*coord),encoding='ascii')
        return
    p=HERE/'Registry.json';reg=load_registry(p) if p.is_file() else None
    close={}
    for p in sorted((HERE/'Certificates').glob('*.v22')):
        cell=tuple(map(int,re.fullmatch(r'H(\d+)A(\d+)Q(\d+)',p.stem).groups()))
        assert cell in wanted and cell not in close
        r=verify_summary(seed(*cell),p.read_text(encoding='ascii'),registry=reg,collect_open=False)
        assert r.proved and not r.open_leaves
        close[cell]={'cell':cell,'closed_leaves':r.closed_leaves,'operators':r.operators}
    assert set(close)==wanted
    data={'key':[3,6],'terminal_prime':P,'alpha':161,'requested':sorted(wanted),
          'verified':list(close.values()),'still_open':[]}
    doc=json.dumps(data,separators=(',',':'))+'\n'; out=HERE/'Receipt.json'
    if a.write:
        with tempfile.NamedTemporaryFile('w',encoding='ascii',newline='\n',dir=HERE,delete=False) as f:
            f.write(doc);tmp=Path(f.name)
        tmp.replace(out)
    if out.is_file(): assert out.read_text(encoding='ascii')==doc
    print(doc,end='')


if __name__=='__main__':main()
