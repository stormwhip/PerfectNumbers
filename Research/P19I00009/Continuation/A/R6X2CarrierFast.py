"""Preserve the stock carrier but skip r0**e once 2**e already exceeds W."""
import sys,inspect,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import R6X2Mass as M

def install():
 C=M.C;src=inspect.getsource(C.carrier);needle='if r0**e>W:continue';assert src.count(needle)==1
 # r0 >= 2 (rough searches progression 1+k, k>=2); W < 2**W.bit_length().
 src=src.replace(needle,'assert r0 >= 2\n            if e>=W.bit_length() or r0**e>W:continue');ns=dict(C.carrier.__globals__);exec(compile(src,'<budget-equivalent carrier>','exec'),ns);C.carrier=ns['carrier']
if __name__=='__main__':install();k,e,*hs=map(int,sys.argv[1:]);print(json.dumps(M.run(e,hs,k)),flush=True)
