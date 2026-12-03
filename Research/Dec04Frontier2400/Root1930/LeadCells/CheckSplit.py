"""No producer or unchecked leaf: rebuild exact powered rows, live heights and all terminal inequalities."""
from pathlib import Path
from functools import cache
import sys,json
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import ExactState as E

def verify(z):
    f,h=z['f'],z['h']; p=E.R.T;t=E.R.SECOND[f];initial={19:30,p:f,t:h};hints=frozenset(map(int,z['hints']));counts=[0,0]
    assert E.state(initial) is not None
    def walk(rows,node):
        if node=='price':assert E.terminal(rows,(p,t),hints);counts[1]+=1;return
        if node=='native':assert E.state(rows) is None;counts[1]+=1;return
        assert type(node) is dict and set(node)=={'p','rows'};r=int(node['p']);hs=E.split(rows,r);assert set(node['rows'])==set(map(str,hs));counts[0]+=1
        for e in hs:walk({**rows,r:e},node['rows'][str(e)])
    walk(initial,z['tree']);return f,h,*counts

def main():
    assert __debug__;files=sorted((H/'Split').glob('*.json'));assert files
    for path in files:print('PASS',verify(json.loads(path.read_bytes())),flush=True)
if __name__=='__main__':main()
