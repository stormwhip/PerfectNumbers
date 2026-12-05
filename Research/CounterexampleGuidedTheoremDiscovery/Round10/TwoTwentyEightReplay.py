"""Cold composition of disjoint exact (7,24):f2:g28 subpackets."""
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Round6'))
from LowTwo import verify


def replay(paths):
    assert __debug__
    domains=None
    forests=set()
    arithmetic=None
    receipts=[]
    for path in paths:
        doc=verify(path)
        assert doc['key']==[7,24] and doc['first']==2 and not doc['key_closed'] and not doc['shards_claimed']
        r=doc['cases']['28']
        signature=(r['pivot'],r['bare_tail'],r['original_domain'],r['narrowed_domain'],r['absence_closed'])
        assert signature[:2]==(2551,285) and len(signature[2])==63
        if domains is None:domains=signature
        assert signature==domains
        here={int(k) for k,a in r['closed_children'].items() if 'floor' in a}
        local={int(k) for k,a in r['closed_children'].items() if 'floor' not in a and a['local']['reason']=='abundance'}
        if arithmetic is None:arithmetic=local
        assert local==arithmetic and not here & local, 'arithmetic support differs'
        assert not here & forests, 'duplicate exact forest across packets'
        assert set(r['remaining'])==set(r['narrowed_domain'])-here-local
        forests.update(here)
        receipts.append({'sha256':doc['sha256'],'forests':sorted(here)})
    assert domains is not None
    remaining=sorted(set(domains[3])-forests-arithmetic)
    return {'key':[7,24],'first':2,'g':28,'pivot':domains[0],'tail':domains[1],
            'compatible_domain':domains[3],'arithmetic_closed':sorted(arithmetic),
            'forest_closed':sorted(forests),'remaining':remaining,'new_closed':[28] if not remaining else [],
            'first_closed':False,'key_closed':False,'shards_claimed':0,'packets':receipts}


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    paths=[Path(a) for a in sys.argv[1:]] or [HERE/f'TwoTwentyEight{s}Packet.json' for s in ('','Mid','Last')]
    print(json.dumps(replay(paths),indent=2))
