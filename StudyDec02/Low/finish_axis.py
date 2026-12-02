"""Independent frontier continuations with a fixed worker count and disjoint checkpoints."""
import argparse,subprocess,sys,json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
H=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--cells',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--hints',type=Path,required=True);p.add_argument('--workers',type=int,default=3);p.add_argument('--rounds',type=int,default=35);a=p.parse_args()
def run(z):
    k,seed=z;folder=a.out/str(k);folder.mkdir(parents=True,exist_ok=True)
    with (folder/'trace.txt').open('w') as log:
        cmd=[sys.executable,'-B',str(H/'forest.py'),'1','--k',str(k),'--ban3','--head','96','--online','--hints',str(a.hints),'--seed',str(seed),'--dir',str(folder),'--rounds',str(a.rounds)];subprocess.run(cmd,stdout=log,check=True)
    best=json.loads((folder/'best1.json').read_bytes());print(k,best['cert']['floor'],flush=True)
plans=[]
for path in a.cells.glob('cell*.json'):
    d=json.loads(path.read_bytes());k=d['rows'][-1][1];seed=a.out/str(k)/'best1.json';seed=seed if seed.exists() else path;f=json.loads(seed.read_bytes())['cert']['floor'];
    if f<2400:plans.append((k,seed))
with ThreadPoolExecutor(a.workers) as pool:list(pool.map(run,sorted(plans)))
