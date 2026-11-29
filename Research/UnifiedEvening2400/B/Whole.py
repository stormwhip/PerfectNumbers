"""Generic canonical-key proof checker. No state-dependent gates on sources."""
import sys,json,gzip
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from First18 import H,C,B,cache,Recheck
from Recheck import exact_absence_bound

def check(p,h):
    assert __debug__;d=json.loads(gzip.decompress((H/f'Whole-{p}-{h}.json.gz').read_bytes()));assert d['P']==[[p,h]];s=C.State([(p,h)]);assert not s.conflict; book=cache(Recheck(d['ecpp'],d.get('pock',{})).prime);assert book(p); r,e,head=d['roots'],d['edges'],d['head'];C.validate_forest(s,r,e,head,book);a=C.Forest(s,r,e,head).lower()[0];b=exact_absence_bound([(p,h)],r,e,head,s.bad,B); assert min(a,b)>B;print('PASS FULL',p,h,'bad',s.bad,len(r),len(e),head,'floor',len(str(a))-1,len(str(b))-1,flush=True)
if __name__=='__main__':check(*map(int,sys.argv[1:]))
