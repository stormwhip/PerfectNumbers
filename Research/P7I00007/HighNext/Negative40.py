"""Mutation tests in memory, bypass the digest deliberately."""
import json,copy,sys
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Verify40 as V
from functools import cache
V.Windows.calculate=cache(V.Windows.calculate)
d=json.loads((H/'Certificate40.json').read_bytes())
def rejects(label,f):
    test=copy.deepcopy(d);f(test)
    try:V.verify(test)
    except (AssertionError,ValueError,KeyError):print('rejected',label);return
    raise AssertionError('accepted '+label)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('assertions required')
    rejects('missing exact exponent',lambda p:p['cases'].pop('4'))
    rejects('unsupported conflict',lambda p:p['cases']['2'].update(type='conflict'))
    rejects('false ordinary root',lambda p:p['cases']['2']['roots'].append(17))
    rejects('duplicate owner',lambda p:p['cases']['2']['edges'].append(p['cases']['2']['edges'][0]))
    rejects('forged mass',lambda p:p['cases']['2'].update(lower=str(10**4000)))
    rejects('invalid ECPP level',lambda p:next(iter(p['ecpp'].values()))[0].__setitem__(2,0))
