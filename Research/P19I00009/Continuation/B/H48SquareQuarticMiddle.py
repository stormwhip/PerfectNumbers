"""Cold h48 square/quartic fourth and eighth captive-height closures."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from H48ExtraOwner import check,P


def run():
    assert __debug__;s=[12,48,P,2,40043070799,4,1973499616798736848621]
    a,b=(check(4,e,'own') for e in (4,8))
    for z,e,f in ((a,4,2689),(b,8,2777)):
        assert z['scope']==s+[e] and z['closed'] and z['floor']==f and not(z['free'] or z['interior'] or z['named'])
    assert a['pairs']==[28564,0] and a['carriers']==[(True,0,{'crt':3832,'shape':1697})]
    assert not(any(b['pairs']) or b['carriers'])
    return dict(scope=s,cut=[4,8],leaves=[a,b],closed=False)

if __name__=='__main__':
    a=ArgumentParser(description=__doc__);a.add_argument('--check',required=True,action='store_true');a.parse_args()
    print(json.dumps(run(),sort_keys=True),flush=True)
