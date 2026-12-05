"""Cold finish h12 A⁶ by last exact K⁶ carrier state."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H12Joint import A,K,run
from Close32W2 import emit


def verify():
    assert __debug__
    z=run(6,'TSAK',ke=6)
    assert z['floor']==2849 and z['pairs']==[0,0,0] and z['qcuts']==0
    s=[12,12,A,6];emit(z,[*s,K,6])
    return dict(scope=s,closed=True,whole_closed=False,remaining=[4],sextic_remaining=[],last_scope=z['scope'],
                prior_required='Part12Q6.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
