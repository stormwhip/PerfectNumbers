"""Entire first fiber, no second-pivot height needed: v_327689 is simultaneously odd and even."""
from pathlib import Path
import sys,json
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from ExactState import R,O,B

def check():
    assert __debug__;T=(19**31-1)//18;r=327689;assert T==R.T and O.owner_registry()(T) and O.owner_registry()(r) and T%4==1
    X=19**30*T;out=T*(T+1);v=R.C.valuation(out,r);assert r not in (19,T) and v==1
    # All remaining prime powers s^e have even e>=2. For any such true row, e+1<=lim since 2^e<=s^e<=B/X.
    lim=(B//X).bit_length()+1;assert r>lim and not any((r-1)%d==0 for d in range(3,lim+1,2))
    # s=0 mod r => sigma=1; s=1 mod r => sigma=e+1!=0; else ord_r(s)>1 is odd and divides both r-1 and e+1, impossible.
    # Hence v_r(sigma(N))=v=1. Since N is odd and perfect, v_r(N)=1 as well. Its sole Euler prime is already T, not r.
    return dict(key=[19,30],first=1,kind='ENTIRE_FIRST_FIBER',fixed_rows=[['19',30],[str(T),1]],euler=str(T),receiver=r,fixed_incoming=v,maximum_length_guard=lim,closed=True)
if __name__=='__main__':print(json.dumps(check()))
