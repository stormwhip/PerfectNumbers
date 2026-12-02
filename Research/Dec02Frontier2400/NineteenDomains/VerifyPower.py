"""Cold replay for 10 q^12 power-gap levels: 7 new above the separate older 3."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from PowerCore import *


def make():
    universe={(a,j) for j in range(6,11) for a in range(7 if j==6 else 0,41 if j==10 else 47)}
    assert len(universe)==222 and check_rough()==38461
    prior={f'{a},10':tries(a,10,10**8) for a in (38,39,40)}
    assert all(row and not row[-1] for row in prior.values())
    power={f'{a},10':power_gap(a,10) for a in range(31,41)}
    assert len(power)==10 and all(row and not row[-1] for row in power.values())
    pset={tuple(map(int,s.split(','))) for s in power};assert pset<=universe
    fresh=tuple(sorted(set(power)-set(prior)))
    assert len(fresh)==7
    return dict(scope='(19,46) v_q=12 exterior linear Euler exponent one',prior=prior,power=power,new=fresh,remaining=sorted(universe-pset))


def main():
    assert __debug__
    p=make();f=HERE/'PowerLevels.json'
    if '--create' in sys.argv:
        f.write_text(json.dumps(p,separators=(',',':'))+'\n',encoding='utf8')
    assert json.loads(json.dumps(p))==load(f)
    for key,stats in p['power'].items():
        print('PASS',key,'power gap',*[x.bit_length() for x in stats[:4]],'bits', 'old overlap' if key in p['prior'] else 'new')
    print('PASS 222 levels = 3 prior + 7 new + 212 remaining')

if __name__=='__main__':main()
