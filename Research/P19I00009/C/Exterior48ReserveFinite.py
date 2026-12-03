"""Cold exact finite emitter scan on the recalculated h48 anonymous-reserve windows."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

C=Path(__file__).resolve().parent
sys.path.insert(0,str(C))
from Exterior48Reserve import cols, project


def windows():
    data=json.loads((C/'Exterior48FiniteReceipt.json').read_bytes())['kernel']
    pool=cols(json.loads((C.parent/'D/Exterior48ExtraOwner.json').read_bytes()))
    prior={tuple(k) for k in data['residual']}; old={tuple(k) for k in data['exclusions']}
    assert len(prior)==127 and len(old)==23 and not prior&old and prior|old==pool.keys()
    z=project({k:pool[k] for k in prior})
    assert z==json.loads((C/'Exterior48ReserveReceipt.json').read_bytes())['with_parity']
    assert len(z['windows'])==30
    return sorted((j,v,int(a),int(b)) for j,v,a,b in z['windows'])


def run(max_width, min_width=0, *, full=None, only=None):
    assert __debug__ and 0<=min_width<=max_width<=1_000_000_000
    full=windows() if full is None else full
    assert len({z[:2] for z in full})==len(full)
    if only is not None:assert only<={z[:2] for z in full}
    def selected(j,v,a,b):return min_width<=b-a<=max_width and (only is None or (j,v) in only)
    tasks=[]
    for j,v,a,b in full:
        if selected(j,v,a,b):
            # Tile inclusively in the odd multiplier lattice, no repeats or holes.
            tasks.extend((j,v,k,min(b,k+2_000_000)) for k in range(a,b+1,2_000_002))
    with TemporaryDirectory(prefix='h48-reserve-finite-') as tmp:
        exe=Path(tmp)/'window'
        subprocess.run(['g++','-std=c++17','-O2','-Wall','-Wextra',str(C/'Exterior48Windows.cpp'),'-lgmpxx','-lgmp','-o',str(exe)],check=True)
        text=''.join(f'{j} {v} {a} {b}\n' for j,v,a,b in tasks)
        proc=subprocess.run([str(exe)],input=text,text=True,capture_output=True,check=True)
    result=[tuple(map(int,line.split())) for line in proc.stdout.splitlines()]
    assert [x[:3] for x in result]==[(j,v,(b-a)//2+1) for j,v,a,b in tasks]
    counts={}
    for j,v,*vals in result:
        assert 0<=vals[1]<=vals[0] and 0<=vals[2]<=vals[1] and 0<=vals[3]+vals[4]<=vals[2]
        counts[j,v]=tuple(a+b for a,b in zip(vals,counts.get((j,v),[0]*5)))
    chosen={(j,v):(b-a)//2+1 for j,v,a,b in full if selected(j,v,a,b)}
    if only is not None:assert chosen.keys()==only
    assert {k:v[0] for k,v in counts.items()}==chosen
    dead={k for k,v in counts.items() if v[-2:]==(0,0)}
    pairs={(j,v) for j,v,_,_ in full}
    return {**({'chunks':result} if max_width>2_000_000 else {}),
            'min_width':min_width,'max_width':max_width,'prior':len(full),'tried':len(chosen),'tiles':len(tasks),
            'exclusions':sorted(dead),'remaining':len(pairs-dead),'residual':sorted(pairs-dead),
            'results':[(*k,*vals) for k,vals in sorted(counts.items())]}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--max-width',type=int,default=2_000_000)
    p.add_argument('--min-width',type=int,default=0);p.add_argument('--compare',type=Path);a=p.parse_args()
    z=run(a.max_width,a.min_width)
    if a.compare:
        expected=json.loads(a.compare.read_bytes())
        observed=json.loads(json.dumps(z))
        # The first 22M run predates recording per-tile counters in stdout.
        # Its inclusive tiling and per-coordinate coverage are still replayed.
        if 'chunks' not in expected:observed.pop('chunks',None)
        assert observed==expected
    print(json.dumps(z,indent=2))
