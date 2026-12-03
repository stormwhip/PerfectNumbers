"""Disjoint selected windows from the 1e10 cyclotomic parity refinement."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from Exterior48ReserveFinite import run

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('coords',nargs='+',help='j:v')
    p.add_argument('--check-parity',action='store_true',help='rerun GMP progression proof')
    p.add_argument('--compare',type=Path)
    a=p.parse_args();assert __debug__
    prior=H/'Exterior48Cyclo10BReceipt.json'
    if a.check_parity:
        subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(H/'Exterior48CycloReserve.py'),
                        '--gmp-bound','10000000001','--compare',str(prior)],stdout=subprocess.DEVNULL,check=True)
    doc=json.loads(prior.read_bytes());assert doc['remaining']==14
    full=[(j,v,int(lo),int(hi)) for j,v,lo,hi in doc['windows']]
    chosen={tuple(map(int,label.split(':'))) for label in a.coords}
    assert len(chosen)==len(a.coords) and all(len(k)==2 for k in chosen)
    r=run(22_000_000,full=full,only=chosen)
    if a.compare:
        expected=json.loads(a.compare.read_bytes())
        observed=json.loads(json.dumps(r))
        # This receipt predates optional per-tile counter export.
        if 'chunks' not in expected:observed.pop('chunks',None)
        assert observed==expected
    print(json.dumps(r))
