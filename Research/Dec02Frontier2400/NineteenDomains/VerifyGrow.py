"""Read-only replay of additions relative to the previously accepted packet."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
# Frozen historical code imports a module literally named Verify; do not
# hold that module name for this sibling checker during dependency import.
import runpy
_v=runpy.run_path(str(Path(__file__).resolve().with_name('Verify.py')))
for _n in ('load','HERE','prior30','raw46','base46_primes','verify_cases'):
    globals()[_n]=_v[_n]


def main():
    if not __debug__: raise SystemExit('Assertions required')
    # FrozenCore consumes optional --repo before this parser.
    name=sys.argv[1] if len(sys.argv)>1 else 'GrowthCerts.json'
    if Path(name).name!=name or len(sys.argv)>2: raise SystemExit('Use one co-located certificate filename')
    q=load(HERE/name);old=load(HERE/'Certificates.json')
    a=prior30();b=raw46();base46_primes()
    assert q['baseline']==old['baseline']
    for k,d in [(30,a),(46,b)]:
        p=q[str(k)];o=old[str(k)];assert set(o['remaining'])==set(d)-set(o['cells'])
        new=verify_cases(p['cells'],k,d)
        assert set(o['remaining'])>=new
        assert set(p['remaining'])==set(o['remaining'])-new and len(p['remaining'])==len(o['remaining'])-len(new)
        print(f'PASS ({19},{k}) growth: {len(o["remaining"])} prior-open = {len(new)} new + {len(p["remaining"])} remaining')
    print('NO FULL KEY OR SHARD')

if __name__=='__main__':main()
