"""Continue a genuinely narrow unresolved exponent subtree until every finite candidate and monotone tail are strict, with fixed validated array of ancestors."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent));from MinTree import *
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);orig=json.loads((HERE/'Indiv_loop8_3_4x30.json').read_bytes())['4,30']['tree'];path=[(435775217851,18),(274445302123588514064220962857,4),(34304990491,16)];term=orig
 for i,(z,f) in enumerate(path):
  assert term['pivot']==z and term['leaf'][str(f)][0]=='open'
  if i<len(path)-1:term=term['child'][str(f)]
 fin=sparse('4,30','loop11',7,240,tuple(path));term['child'][str(path[-1][1])]=fin
 # Mixed modes: original nodes verified with loop8, newly attached branch with loop11.
 print('open remaining',open_count(orig),flush=True);(HERE/'Complete4x30.json').write_text(json.dumps({'top':'Indiv_loop8_3_4x30.json','extra':path,'mode':'loop11','sub':fin,'win':not open_count(orig)}))
