"""Cold single-entry exact verifier for complete height leaves (not the parent)."""
from pathlib import Path
import argparse,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from R6TenSplit import run as ten
from R6TwelveSplit import run as twelve
from R6Replay import gmpy2

def check(es):
    assert __debug__ and es and len(es)==len(set(es)) and set(es)<={10,12};out=[]
    for e in es:
        z=ten('all') if e==10 else twelve('both');expected={'four':2557,'six':2541,'tail':2423} if e==10 else {'tail':2415,'square':2500}
        assert z['scope']==[18,1,3,18,5,e] and z['owner']=={10:12207031,12:305175781}[e]
        assert z['banned']==([2,8,10] if e==10 else 4)
        assert [r['piece'] for r in z['rows']]==list(expected)
        for row in z['rows']:
            r=row['result'];assert r['v5']==e and r['closed'] is True and r['lower_floor']==expected[row['piece']]
            assert row['stats'][e]==dict(bases=1791 if e==10 else 1790,terms=484648,floor=r['lower_floor'])
        out.append(z)
    return dict(parent=[18,1,3,18],closed_v5=es,scope_only=True,arithmetic='Python' if gmpy2 is None else 'GMP',certificates=out)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('es',type=int,nargs='*',default=[10,12]);print(json.dumps(check(p.parse_args().es)),flush=True)
