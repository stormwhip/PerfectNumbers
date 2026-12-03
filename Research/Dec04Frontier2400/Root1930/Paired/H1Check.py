"""Stock V22 replay from the original exact f=2,h=1 seed, not a conditional subroute."""
from pathlib import Path
from functools import lru_cache
import json,gzip,runpy,re,sys
from hashlib import sha256
D=Path(__file__).resolve().parent;H=D.parent;W=D/'Work';G=runpy.run_path(str(D/'Leaves.py'));M=G['M'];V=M['Verify'];A=G['piv'][1];seed=M['seed'](2,1)
def verify(build=False):
    assert __debug__; base=G['registry']()
    if build:
        B,s=V._seed(seed,base);nodes=['V22CERT1',f'split {A}'];
        for st in V._split(s,V._arithmetic(s),A,B):
            e=dict(st.exact)[A];a=V._arithmetic(st)
            if a.conflict:nodes+=['conflict']
            elif a.x*a.d>B:nodes+=['size']
            elif a.sigma>2*a.x:nodes+=['over']
            elif e in (14,18):nodes+=(H/f'F2H1/H{e}.v22').read_text().splitlines()[1:]
            elif e in (2,12,16):
                f=W/('O1E2Complete.v22' if e==2 else f'O1E{e}Joined.v22');nodes+=f.read_text().splitlines()[1:]
            else:nodes+=gzip.decompress((D/f'Leaves/H1E{e}.gz').read_bytes()).decode().splitlines()[1:]
        b=('\n'.join(nodes)+'\n').encode();nums=set(re.findall(rb'\b\d{20,}\b',b));pool={}
        for f in W.glob('P[0-9a-f]?????????????.json'):
            obj=json.loads(f.read_bytes())['ecpp'];pool.update({k:v for k,v in obj.items() if k.encode() in nums})
        (D/'H1Owners.json').write_text(json.dumps({'schema':'V22ECPP1','ecpp':pool},indent=2)+'\n');
    else:b=gzip.decompress((D/'H1Full.tree.gz').read_bytes())
    from BigPrime import PrimeRegistry
    chains=json.loads((D/'H1Owners.json').read_bytes())['ecpp'];
    @lru_cache(None)
    def reg(p):
        k=str(p); return (k in chains and PrimeRegistry({k:chains[k]})(p)) or base(p)
    r=V.verify_summary(seed,b.decode(),registry=reg,collect_open=False); assert r.proved and not r.open_leaves
    if build:(D/'H1Full.tree.gz').write_bytes(gzip.compress(b,mtime=0))
    print(json.dumps(dict(kind='EXACT_SECOND',key=[19,30],f=2,h=1,closed=r.closed_leaves,open=r.open_leaves,sha256=sha256(b).hexdigest(),operators=r.operators)),flush=True)
if __name__=='__main__':verify(sys.argv[1:]==['--build'])
