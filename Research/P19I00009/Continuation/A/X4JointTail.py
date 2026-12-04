"""Additional paid child closures within the x4 square joint ledger."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from X4JointEnd import run

PAIRS=[(2,18),(12,10),(16,6),(18,2),(2,12),(2,16),(12,6),(12,8)]

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');a=p.parse_args();z=run(PAIRS)
    assert all(v['closed'] for v in z['results'])
    if a.check:assert z==json.loads(Path(__file__).with_name('X4JointTailReceipt.json').read_bytes())
    print(json.dumps(z,sort_keys=True))
