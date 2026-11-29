"""Offline stdlib-only replay of all final witnesses; no JSON summary is trusted."""
import sys
from pathlib import Path
import subprocess
base=Path(__file__).resolve().parent
if __name__=='__main__':
    if not __debug__: raise SystemExit('do not disable assertions')
    for f in [base.parent/'F/PriceAudit.py']+[base/(s+'.py') for s in ('Root31','Final31','Narrow31','Internal','Price','Ordinary','Overlap','Second','Block276')]:
        subprocess.run([sys.executable,'-I','-S','-B',str(f)],check=True)
    print('PASS all conditional lattice, price and overlap witnesses.')
