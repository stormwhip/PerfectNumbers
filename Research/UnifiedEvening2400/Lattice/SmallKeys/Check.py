"""One-shot stdlib-only replay; run from any working directory."""
from pathlib import Path
import subprocess,sys
base=Path(__file__).resolve().parent
if __name__=='__main__':
    for s in ('Internal','Cubic','FreeEuler','CAxis','HighCaps','OneHigh','TwoHigh','FiveTail','COne'):
        subprocess.run([sys.executable,'-I','-S','-B',str(base/(s+'.py'))],check=True)
    print('PASS canonical (3,12), B=10^2400. H counts non-Euler prime bases of actual exponent >=4.')
    print('A 3^12,797161^1 Euler,398581^102: excludes H<=5; H>=6; true square supply >=40; internal row <=29.')
    print('B 3^12,797161^1 Euler,398581^108: excludes H<=5; H>=6; true square supply >=55; internal row <=30.')
    print('C 3^12,797161^96, arbitrary Euler q^alpha: excludes H<=3; H>=4; internal ordinary row <=27; j>=24 implies alpha=1.')
    print('All three full terminals still OPEN. No exact key or shard closure.')
