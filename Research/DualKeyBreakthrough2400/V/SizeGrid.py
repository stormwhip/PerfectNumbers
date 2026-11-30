"""Conservative exact set difference vs old 2251: q<10^598 excludes any minimum CRT representative at or above cutoff."""
from pathlib import Path
import sys
old=Path(__file__).resolve().parents[2]/'Conserved2400/D';sys.path.insert(0,str(old));from Transfer import final
if __name__=='__main__':
 _,mass,crt=final();frozen=set(mass)|set(crt);assert len(frozen)==2251
 new={(i,j) for i in range(1,269) for j in range(1,102) if 2*31**i*3229**j-1>=10**598};assert frozen<=new and len(new)==2412;print('old',len(frozen),'new size only',len(new-frozen),'combined',len(new|frozen),'left',27068-len(new|frozen))
