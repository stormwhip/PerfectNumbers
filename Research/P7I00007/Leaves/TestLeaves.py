"""Adversarial checks on three false promotions (the full tree test is ReplayLeaves)."""
import json, sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from ReplayLeaves import Verify, check

assert __debug__
records=json.loads((here/'Intersection.json').read_text())['entries']
leaves=json.loads((here/'OpenLeaves.json').read_text())['leaves']

def reject(rec,**changes):
    l=leaves[rec['index']];state=Verify.State(tuple(map(tuple,l['exact'])),frozenset(l['present']),frozenset(l['ban']))
    check(l,state,rec)
    try:check(l,state,dict(rec,**changes))
    except AssertionError:return
    raise AssertionError('accepted corrupted claim')

r=next(r for r in records if r['baseline']=='fixed-euler'); reject(r,baseline='base-size')
r=next(r for r in records if r['windows'][0]=='open' and 3 in leaves[r['index']]['present']); reject(r,windows=['split3',*r['windows'][1:]])
r=next(r for r in records if r['windows'][0]=='open'); reject(r,windows=['road',*r['windows'][1:]])
print('Rejected 3 invalid leaf promotions.')
