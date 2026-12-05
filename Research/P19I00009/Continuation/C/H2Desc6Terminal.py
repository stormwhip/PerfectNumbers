"""Cold scoped f18/h2 primary-sixth descendant at exponent six."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import H2Desc as D


def run():
    assert __debug__
    z=D.run(6,heights=(6,))['cuts'][0];b=z['linear'];k=z['scope']
    assert {'other','exterior_named'}<=set(z['two_target']['strict_roles']) and b['closed_interior']
    c=D.run(6,carrier=6,details=True);assert c['scope']==k==b['scope'] and c['targets']==b['targets'] and c['role']=='exterior_unnamed_linear_euler'
    assert len(c['sources'])==2 and all(t['closed'] for t in c['sources'])
    s=c['sources'][1]['scan'];assert s['index']==19 and not any(s[x] for x in ('guarded','hit_guard','divisors','oversize','wide'))
    return dict(scope=k,two_target=z['two_target'],linear=b,carrier=c,closed=True)


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');a=ap.parse_args();z=json.loads(json.dumps(run()))
    if a.check:assert z==json.loads((HERE/'H2Desc6Terminal6Receipt.json').read_bytes())
    print(json.dumps(z,indent=2))
