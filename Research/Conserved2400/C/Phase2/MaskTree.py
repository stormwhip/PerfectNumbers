"""Ordinary support-aware splitting: if 3 is forced by fixed components then 5 cannot occur (direct abundance), and every certified split still checks the entire even exponent domain."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Indiv import *
def ban5(n):
 rows,T=state_rows()[n];st=C.State(rows);assert st.D%3==0 and sig(7,486)*sig(3,2)*sig(5,2)>2*7**486*3**2*5**2 and (3%4!=1 or (3+1)%T) and (5+1)%T;return [5]
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);mode=sys.argv[1];depth=int(sys.argv[2]);ns=sys.argv[3:];out={};file=HERE/f'No5_{mode}_{depth}_{ns[0].replace(",","x")}.json'
 for n in ns:
  tr=search(n,mode,depth,absent=ban5(n));oc=open_count(tr);out[n]={'tree':tr,'win':not oc,'mode':mode,'floor':2400 if not oc else 0};file.write_text(json.dumps(out));print(n,oc,'first',[(f,r[1]) for f,r in tr['leaf'].items() if r[0]=='open'],flush=True)
