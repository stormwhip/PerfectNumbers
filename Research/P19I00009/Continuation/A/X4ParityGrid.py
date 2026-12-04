"""Replay exact full x4-square joint grid with cyclotomic parity top-ups."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4Grid import run as grid
from X4Parity import run as price


def run():
    a=grid();live=a['open'];res=[price(e,f) for e,f in live]
    for (e,f),z in zip(live,res):assert z['scope'][:-4]==a['scope'] and z['scope'][-4:]==[a['axes'][0],e,a['axes'][1],f]
    return dict(scope=a['scope'],axes=a['axes'],live=live,results=res,open=[h for h,z in zip(live,res) if not z['closed']],new_original_exclusions=[])

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args();z=run()
    if a.check:assert z==json.loads(Path(__file__).with_name('X4ParityGridReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
