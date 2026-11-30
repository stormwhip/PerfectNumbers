"""Exact support refinement for final 7:486 cell (2,30), small-support mask 1."""
from pathlib import Path
import sys,json
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'C/Phase2'));import PathAbundance as P
from DualOptimize import Model,C,B

def search(mode,head):
    rows={}
    for p in (31,37,43,23,47,53,61,73,97,127,151,163,223,331,1093,5779):
        if p==5779:continue
        P.SM=(3,5,11,13,p);r=[P.ancestry('2,30',mode,1+16*i,head=head) for i in range(2)];rows[p]=r;print(p,r,flush=True)
        if all(a!='open' for a,b in r):break
    (H/'Last230-Test.json').write_text(json.dumps(rows))
if __name__=='__main__':sys.set_int_max_str_digits(0);search('spec23',96)
