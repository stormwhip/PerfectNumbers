"""Exact continuation of the frozen 158-cell alpha165 stock complement."""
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
SCOUT_SHA='f0d690488ea7ec2bff1730afb9ddce654ec61433e07e92c549f9456ff75af9e5'
Q5_SHA='f28f7b8e4094c98042a63a554d7127c50724daa6e039bd340c44ca818579428d'


def pinned(path,digest):
    raw=path.read_bytes().replace(b'\r\n',b'\n')
    assert sha256(raw).hexdigest()==digest
    return json.loads(raw)


def label(h,a,q): return f'H{h}A{a}Q{q}'


def seed(h,a,q):
    return 'V22SEED1\nbound 2400\n'+''.join(f'exact {p} {e}\n' for p,e in ((3,6),(1093,2),(P,h),(q,a)))+''.join(f'ban {p}\n' for p in BAN)


@cache
def history():
    p=HERE.parent
    raw=pinned(p/'Euler36165Scout/Census.json',CENSUS_SHA)
    H={(r['h'],r['alpha']):r['open'] for r in raw if r['alpha']==165}
    assert [len(H[h,165]) for h in (102,108)]==[92,76]
    scout=pinned(p/'Euler36165StockScout/ScoutReceipt.json',SCOUT_SHA)
    covered={tuple(c['cell']) for c in scout['verified']}
    assert len(covered)==8 and not scout['still_open_in_scout']
    q5=pinned(p/'Euler36165Scout/Q5Receipt.json',Q5_SHA)
    guarded={tuple(c['cell']) for c in q5 if c['closed'] is True}
    assert guarded=={(102,165,5),(108,165,5)} and not (covered&guarded)
    full={(h,a,q) for (h,a),qs in H.items() for q in qs}
    assert covered|guarded<=full
    remaining=full-covered-guarded
    assert [sum(c[0]==h for c in remaining) for h in (102,108)]==[87,71]
    return {(h,165):sorted(q for z,a,q in remaining if z==h) for h in (102,108)}


def target(hist): return {(h,a,q) for (h,a),qs in hist.items() for q in qs}


def batches():
    H=history(); order=sorted(target(H),key=lambda c:(-c[0],-c[2]))
    return tuple(tuple(order[i:i+20]) for i in range(0,len(order),20))


def publish(path,doc):
    with tempfile.NamedTemporaryFile('w',encoding='ascii',newline='\n',dir=path.parent,delete=False) as f:
        f.write(json.dumps(doc,separators=(',',':'))+'\n'); tmp=Path(f.name)
    tmp.replace(path)


def main():
    assert __debug__
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--prepare',action='store_true')
    p.add_argument('--batch',type=int,choices=range(1,9))
    p.add_argument('--write',action='store_true')
    a=p.parse_args(); bs=batches(); all_cells=target(history())
    chosen=set(bs[a.batch-1]) if a.batch else all_cells
    if a.prepare:
        assert not a.write
        for c in sorted(chosen): (HERE/'Work'/(label(*c)+'.seed')).write_text(seed(*c),encoding='ascii')
        return
    rpath=HERE/'Registry.json'; reg=load_registry(rpath) if rpath.is_file() else None
    verified={}
    for f in sorted((HERE/'Certificates').glob('*.v22')):
        c=tuple(map(int,re.fullmatch(r'H(\d+)A(\d+)Q(\d+)',f.stem).groups()))
        assert c in all_cells
        if c not in chosen: continue
        r=verify_summary(seed(*c),f.read_text(encoding='ascii'),registry=reg,collect_open=False)
        assert r.proved and not r.open_leaves
        verified[c]={'cell':c,'closed_leaves':r.closed_leaves,'operators':r.operators}
    result={'batch':a.batch,'requested':sorted(chosen),'verified':list(verified.values()),'still_open':sorted(chosen-verified.keys())}
    rec=HERE/'Receipts'/('Full.json' if a.batch is None else f'Batch{a.batch}.json')
    if a.batch is None: assert not result['still_open'] and len(verified)==158
    if a.write: publish(rec,result)
    if rec.is_file(): assert json.dumps(json.loads(rec.read_bytes()),separators=(',',':'))==json.dumps(result,separators=(',',':'))
    print(json.dumps(result,separators=(',',':')))


if __name__=='__main__':main()
