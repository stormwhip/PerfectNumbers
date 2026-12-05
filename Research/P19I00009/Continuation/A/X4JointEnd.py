"""Combine genuine paid x4 square grid leaf closures with the parity ledger."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4ParityGrid import run as parity
from X4GridPrice import run as price


def run(selected):
    z=parity();base=z['scope'];live=z['open'];n={tuple(h) for h in live}
    assert len(set(selected))==len(selected) and set(selected)<=n
    out=[]
    for e,f in selected:
        v=price(e,f);assert v['scope']==base+[z['axes'][0],e,z['axes'][1],f]
        out.append(v);print(e,f,v,flush=True,file=sys.stderr)
    d={h for h,v in zip(selected,out) if v['closed']}
    return dict(scope=base,axes=z['axes'],live=live,results=out,open=[h for h in live if tuple(h) not in d],new_original_exclusions=[])

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('pair',nargs='*');ap.add_argument('--check',action='store_true');a=ap.parse_args()
    pairs=[tuple(map(int,h.split('x'))) for h in a.pair] if a.pair else [(2,18),(12,10),(16,6),(18,2)]
    assert all(len(h)==2 for h in pairs);z=run(pairs)
    if a.check:assert not a.pair and z==json.loads(Path(__file__).with_name('X4JointEndReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
