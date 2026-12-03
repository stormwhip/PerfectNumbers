"""Independently check the declared trees of exact-owner price splits."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Owners import main,reg,ROOT,S,T
from Domains import split,state

def check(path):
    data=json.loads(path.read_bytes());f,h=data['f'],data['h'];rows=[(19,30),(T,f),(S[f],h)];hints=tuple(map(int,data['hints']));results=[];assert all(reg(q) for q,_ in rows)
    def walk(add,node):
        if node=='native':assert not state(rows+add,())[1];return
        if node=='price':
            proof=main(f,h,hints,add);assert proof['closed'],(add,proof);results.append((add,proof));return
        p=int(node['p']);assert reg(p);dom,tail=split(rows+add,p);assert dom==sorted(map(int,node['rows']));print('split',p,dom,tail,flush=True)
        for e in dom:walk(add+[(p,e)],node['rows'][str(e)])
    walk([],data['tree']);print('PASS',f,h,len(results),flush=True)
if __name__=='__main__':
    for path in sys.argv[1:]:check(Path(path))
