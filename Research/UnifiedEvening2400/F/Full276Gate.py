"""Default always cold all inherited arithmetic and the complete new immutable DAG. No cache acceptance."""
from pathlib import Path
from hashlib import sha256
import json,sys
F=Path(__file__).resolve().parent;sys.path.insert(0,str(F));import Full276 as A
if __name__=='__main__':
    if not __debug__:raise RuntimeError('no -O')
    p=F.parent/'Hybrid/Tree276.json.gz';assert sha256(p.read_bytes()).hexdigest()=='6e2db9a6b5c85f5eec058e6e3e05fdb1a643dd936793f9a098e690c93e6627da'
    assert sha256((A.BASE/'Book64.json.gz').read_bytes()).hexdigest()=='c62acd10a25beebf46c193ad9fd6603de20283ebcd91654ad1a2980718ef9262'
    A.history();assert A.run(p)==[]
    old=json.loads((A.AST/'OpenFrontier.json').read_bytes())['ShardRemainders'];elim={(19,222),(19,276)};touched={k:set(map(tuple,v)) for k,v in old.items() if any(tuple(kt) in elim for kt in v)};assert touched=={'P19_I00046':{(19,222)},'P19_I00057':{(19,276)}}
    after={k:set(map(tuple,v))-elim for k,v in old.items() if set(map(tuple,v))-elim};assert (3072-len(after),len(after),len(set.union(*after.values())),sum(len(v)==1 for v in after.values()),sum(map(len,after.values())))==(3033,39,48,31,52)
    print('PASS: (19,276) full key. With separately accepted (19,222), 3033 closed / 39 open / 48 keys / 31 singleton shards.')
