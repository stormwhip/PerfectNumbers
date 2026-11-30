"""Singleton f=4 Q=1 Z=6 endpoint: exact proved factor-bank of Phi_7(Z)."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent));from Reroot import *
Z=28526906523160405601;BIG=8326931904269015461040752447463729760914825227623574307397731944395504812994241543;EX=[11520972650764963,5617640140727657323,BIG]
if __name__=='__main__':
 assert __debug__;q=A.Q[4];configure('NextBank.json','NextChains.json');cc=A.cache(A.Recheck(json.loads((H/'ZChain.json').read_bytes()),{}).prime);assert all(cc(p) for p in EX) and A.prod(EX)==A.sig(Z,6);orig=A.check;ck=lambda p:cc(p) if p in EX else orig(p)
 for m in (A,M,S):m.SMALL=list(m.SMALL)+EX;m.check=ck
 op=A.child_domain([(7,34),(A.T,4)],(19,),q)[0]['1'];pk=A.child_domain(op,(19,),Z)[0]['6'];w=A.calc(4,1,pk);print('ZLAST',w,flush=True)
 if w is None:assert S.run(4,1,(3,5,11,13,17),rows=pk)
