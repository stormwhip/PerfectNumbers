"""Read-only comparator: replay ONLY changed/new proof modes between two immutable manifests.
Not an independent proof implementation; use GridCheck.py for independent arithmetic.
"""
from pathlib import Path
from collections import Counter
import json,sys,hashlib
C=Path(__file__).resolve().parent.parent/'C';H=C/'Phase2';sys.path.insert(0,str(H));import Delta as D

def main(before,after):
    a,b=[json.loads((H/f'Delta{i}.json').read_bytes()) for i in (before,after)];frozen=json.loads((C/'Result.json').read_bytes());base=set(frozen['left']);assert len(base)==len(frozen['left'])==402
    for v in (a,b):
        assert hashlib.sha256((C/'Result.json').read_bytes()).hexdigest()==v['frozen_136_sha256'];l=set(v['left']);r=set(v['closed']);assert len(l)==len(v['left']) and not l&r and l|r==base
    assert set(a['closed'])<=set(b['closed']);ns=[n for n in b['closed'] if a['closed'].get(n)!=b['closed'][n]];print('old/new/changed',len(a['closed']),len(b['closed']),len(ns),flush=True)
    for n in ns:D.check(n,*b['closed'][n]);print('PASS',n,b['closed'][n][0],flush=True)
    print('PASS',len(ns),'changes, remain',len(b['left']),flush=True)
if __name__=='__main__':
    assert __debug__;sys.set_int_max_str_digits(0);main(*map(int,sys.argv[1:]))
