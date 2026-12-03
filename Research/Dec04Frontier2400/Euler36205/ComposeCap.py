"""Check that exact historical and V22 coverage composes to conditional Euler ceilings."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
V=HERE.parents[1]/'ProofTreeV22'
REPO=V.parents[1]
sys.path.insert(0,str(V))
from BigPrime import load_registry
from Euler36Lower import BAN,P,PACKETS,replay
from Frontier import open_queries,load
from Verify import verify_summary


def cold(path,*args):
    child=subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(path),*args],
                         cwd=REPO,check=True,capture_output=True,text=True,encoding='utf-8')
    return child.stdout


def high():
    # Frontier verifies LF-normalized archive SHA-256 and requires exact
    # equality of Flash's residual lists with the 13+6 LateHeights coordinates.
    qs=open_queries()
    ledger=json.loads((V/'Results.json').read_bytes())
    proofs=ledger['proved_high_euler_pairs']
    assert len(proofs)==len({x['query'] for x in proofs})==19
    reg=load_registry(V/'Certificates/E36Primes.json')
    counts={}
    for h in (102,108):
        old=load(REPO,f'late{h}')
        want={(q,int(a)) for a,vals in old.items() for q in vals}
        got=set()
        for p in proofs:
            name=p['query']
            if not name.startswith(f'3x6.B2-{h}.'):continue
            entry=qs[name]
            assert entry.scope=='euler-pair' and tuple(map(tuple,entry.rows[:3]))==((3,6),(1093,2),(P,h))
            q,a=entry.rows[-1]; assert a>225 and (q,a) in want-got
            seed=(V/'Certificates'/p['seed']).read_text(encoding='ascii')
            text=(V/'Certificates'/p['proof']).read_text(encoding='ascii')
            direct='V22SEED1\nbound 2400\n'+''.join(f'exact {x} {e}\n' for x,e in ((3,6),(1093,2),(P,h),(q,a)))+''.join(f'ban {x}\n' for x in sorted(BAN))
            assert seed==entry.seed(registry=reg)==direct
            assert sha256(text.encode('ascii')).hexdigest()==p['proof_sha256']
            r=verify_summary(seed,text,registry=reg,collect_open=False)
            assert r.proved and r.closed_leaves==p['leaves'] and sum(r.operators.values())==p['nodes']
            got.add((q,a))
        assert got==want and len(got)=={102:13,108:6}[h]
        counts[h]=len(got)
    return counts


def main():
    assert __debug__
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--endpoint',action='store_true',help='also require both alpha=205 slices fully proved')
    a=p.parse_args()
    counts=high()
    for name,*args in PACKETS:
        replay(V/'Certificates'/name,*args)
    empty={h:set() for h in counts}
    for name,digest,*_ in PACKETS:
        d=json.loads((V/'Certificates'/name).read_bytes())
        for row in d['slices']:
            if not row['open_bases']:empty[row['h']].add(row['alpha'])
    for n,levels in ((36225,{225,185,189}),(36217,{217}),(36213,{213})):
        script=HERE.parent/f'Euler{n}'/'Replay.py'
        report=json.loads(cold(script).splitlines()[-1]); assert report['key']==[3,6] and report['terminal_prime']==P
        assert {(r['h'],r['alpha']) for r in report['slices']}=={(h,l) for h in counts for l in levels}
        for r in report['slices']:
            assert not r['still_open']
            empty[r['h']].add(r['alpha'])
    ceiling={}
    if a.endpoint:
        report=json.loads(cold(HERE/'Replay.py').splitlines()[-1]);assert report['key']==[3,6] and report['terminal_prime']==P
        assert {(r['h'],r['alpha']) for r in report['slices']}=={(102,205),(108,205)}
        for r in report['slices']:
            assert not r['still_open']
            empty[r['h']].add(205)
    for h,ls in empty.items():
        x=225
        while x in ls:x-=4
        assert x==(201 if a.endpoint else 205)
        ceiling[h]=x
    receipt={'key':[3,6],'prefix':[[3,6],[1093,2],[P,'h']],'bans':BAN,'bound_digits':2400,
             'inherited_high_layer_census':'pinned LateHeights; archive arithmetic not replayed here',
             'newly_replayed_high_pairs_above_225':counts,'complete_layers_at_or_below_225':{h:sorted(v) for h,v in empty.items()},
             'conditional_alpha_ceiling':ceiling}
    text=json.dumps(receipt)
    assert json.loads(text)==json.loads((HERE/f'Cap{201 if a.endpoint else 205}.json').read_bytes())
    print(text,flush=True)


if __name__=='__main__':main()
