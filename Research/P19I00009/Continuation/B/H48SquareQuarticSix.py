"""Cold exact h48 square/quartic captive sextic carrier."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H48ExtraOwner import check,P


def run():
    assert __debug__;z=check(4,6,'own')
    assert z['scope']==[12,48,P,2,40043070799,4,1973499616798736848621,6]
    assert z['closed'] and not(z['free'] or z['interior'] or z['named']) and z['floor']==2683
    assert z['pairs']==[69209,0,0] and z['carriers']==[(True,0,{'crt':4962,'shape':2343})]
    return z

if __name__=='__main__':
    a=ArgumentParser(description=__doc__);a.add_argument('--check',required=True,action='store_true');a.parse_args()
    print(json.dumps(run(),sort_keys=True),flush=True)
