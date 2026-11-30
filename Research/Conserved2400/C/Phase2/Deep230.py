"""Truth-domain refinement for 2,30 via deeper certified columns: choose a truly forced root exponent branch, then identify whether each of 3/5/11/13 can occur as a true factor by exact data. No projected Cartesian multiplication."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Indiv import *

def scan(n,mode,z):
 st=C.State(state_rows()[n][0]);vs,ee,ck=graphmode(mode);assert st.D%z==0 and ck(z);out=sample(n,z,mode);return out
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);n='2,30';mode=sys.argv[1];z=int(sys.argv[2]);tr=scan(n,mode,z);print(n,z,[(f,r[1]) for f,r in tr['leaf'].items() if r[0]=='open'],flush=True);(HERE/f'D230_{mode}_{z}.json').write_text(json.dumps(tr))
