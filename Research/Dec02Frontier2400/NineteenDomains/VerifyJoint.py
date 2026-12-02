"""Cold proof for the parity-fed internal-emitter level extension."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from JointCore import *
from RoughCore import rough_floor
from subprocess import run


def make(include=None):
    universe={(a,j) for j in range(6,11) for a in range(7 if j==6 else 0, 41 if j==10 else 47)}
    ps=load(HERE/'PowerLevels.json')
    prior={tuple(map(int,s.split(','))) for s in ps['power']}
    assert prior=={(a,10) for a in range(31,41)} and set(map(tuple,ps['remaining']))==universe-prior
    thresholds={a:10**6 for a in (28,29,30)}
    thresholds[27]=56000000
    if include is not None:thresholds[26]=include
    checks={r:rough_floor(r) for r in set(thresholds.values()) if r<=56000000}
    for r in set(thresholds.values())-checks.keys():
        assert '--scanner' in sys.argv,'large exact trial requires compiled RoughScanner.cpp'
        tool=sys.argv[sys.argv.index('--scanner')+1]
        command=[tool,str(r),'26','10800','13','1']
        cp=run(command,input=f'{Z}\n{q}\n',text=True,capture_output=True,timeout=10800,check=True)
        assert cp.stdout.strip()==f'PASS {r} 26 1 {(r-1)//26}', cp.stdout
        checks[r]=r+1
    assert all(checks[r]==r+1 for r in checks) and check_rough()==38461
    assert isqrt(Z)**2!=Z
    result={}
    for a,r in thresholds.items():
        base=emission_intervals(a,10)
        assert base and all(k==2 and c==4 for k,c,_,_ in base)
        assert domain(a,10,r+1)==[]
        result[f'{a},10']={'trial':r,'tested':(r-1)//26,'intervals_before':base}
    new={(a,10) for a in thresholds}
    assert not new&prior and new<=universe
    return dict(prior=sorted(prior),new=result,remaining=sorted(universe-prior-new))


def main():
    assert __debug__
    full='--large' in sys.argv
    p=make(7561728052 if full else None)
    f=HERE/('JointLevelsLarge.json' if full else 'JointLevels.json')
    if '--create' in sys.argv:f.write_text(json.dumps(p,separators=(',',':'))+'\n')
    assert load(f)==json.loads(json.dumps(p))
    for k,v in sorted(p['new'].items()):print('PASS q^12 parity-fed level',k,'trial',v['trial'],'terms',v['tested'],flush=True)
    print('PASS level partition: 222 = 10 prior + %d new + %d remaining'%(len(p['new']),len(p['remaining'])),flush=True)

if __name__=='__main__':main()
