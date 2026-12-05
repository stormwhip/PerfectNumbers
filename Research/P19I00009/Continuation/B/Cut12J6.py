"""Cold cut the exact h12 A⁴ J⁶ state using its complete sigma product."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H12Joint import A,J,run
from Close32W2 import emit


def verify():
    assert __debug__
    s=[12,12,A,4,J,6];z=run(4,'TSAJ',je=6)
    assert z['floor']==2696 and z['pairs']==[1337,0] and z['qcuts']==12
    assert [a['stats'].get('crt',0) for a in z['carriers']]==[294,0]
    emit(z,s)
    return dict(scope=s,closed=True,whole_closed=False,remaining=[4],quartic_remaining=[2,4],
                prior_required='Part12Q4More.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',required=True,action='store_true');p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
