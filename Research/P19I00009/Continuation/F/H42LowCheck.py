"""Cold checked h42 lower direct exclusions, bound to the certified upper split."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H42 import FACT,seed
from H42Low import run
from Close64 import exact_split

LOW=[1,2,4,5,6,8,9,10,12,13,14,16,17,18]
UP=[20,21,22,24,25,26,28,29,30,32,33,34,36,37,38,40,41]
DIRECT=[13,14,17,18]

def check():
    assert __debug__
    z=dict(run(DIRECT))
    s=exact_split(seed(42),FACT[1],[*LOW,*UP]);assert s['first_unaffordable']==83
    assert list(z)==DIRECT and all(w['closed'] for w in z.values())
    assert z[14]['method']=='exact_abundance' and z[14]['numerator']>2*z[14]['denominator']
    assert z[13]['floor']==2537 and z[17]['floor']==2701
    assert all(c['complete'] and not c['open'] for c in z[18]['carriers'])
    assert [c['stats']['crt'] for c in z[18]['carriers']]==[49066,468,4920]
    return dict(scope=[12,42],primary=s,upper_complement=LOW,
                direct_low_closed=DIRECT,remaining_after_direct=[e for e in LOW if e not in DIRECT],
                separately_verified_L4=4,whole_cell=False)

if __name__=='__main__':
    assert sys.argv[1:] in ([],['--check'])
    print(json.dumps(check()),flush=True)
