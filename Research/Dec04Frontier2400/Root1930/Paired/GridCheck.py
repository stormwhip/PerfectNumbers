"""Cold-check the entire f2.h2 geometry from original stock seed, recording only exact true residuals."""
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
import runpy,gzip,json,re,sys
D=Path(__file__).resolve().parent;W=D/'Work';H=D.parent;g=runpy.run_path(str(D/'Leaves.py'));M=g['M'];F=g['F'];C,A,U=(F[k] for k in ('C','A','U'));V=M['Verify'];seed=M['seed'](2,2)

def build(reg):
    B,s=V._seed(seed,reg); old=gzip.decompress((H/'F2H2/C6Refined.tree.gz').read_bytes()).decode().splitlines();assert [i for i,l in enumerate(old) if l=='open']==[3,4,8];
    def split(st,q,fn):
        lines=[f'split {q}'];
        for child in V._split(st,V._arithmetic(st),q,B):
            e=dict(child.exact)[q];a=V._arithmetic(child)
            if a.conflict:lines+=['conflict']
            elif a.x*a.d>B:lines+=['size']
            elif a.sigma>2*a.x:lines+=['over']
            else:lines+=fn(child,e)
        return lines
    def childA(st,e):
        if e not in {4,6,10,12}:return (W/f'C4D{e}.v22').read_text().splitlines()[1:]
        def grid(k,x):
            fs=[W/f'G{e}U{x}{ext}.v22' for ext in ['Fix','GF','']];
            for f in fs:
                if f.exists():
                    ls=f.read_text().splitlines();
                    if ls and 'open' not in ls:return ls[1:]
            return ['open']
        return split(st,U,grid)
    st=V._seed(seed+f'exact {C} 4\n',reg)[1]; old[8:9]=gzip.decompress((D/'C6A4.tree.gz').read_bytes()).decode().splitlines()[1:];old[4:5]=split(st,A,childA);old[3:4]=gzip.decompress((D/'C2Full.tree.gz').read_bytes()).decode().splitlines()[1:];return ('\n'.join(old)+'\n').encode()
def verify(create=False):
    assert __debug__;base=g['registry']();chains={}
    if create:
        b=build(base);nums=set(re.findall(rb'\b\d{20,}\b',b));
        for f in [D/'C2Owners.json',*W.glob('P[0-9a-f]?????????????.json')]:chains.update({k:v for k,v in json.loads(f.read_bytes())['ecpp'].items() if k.encode() in nums})
    else:
        obj=json.loads(gzip.decompress((D/'H2Grid.json.gz').read_bytes()));b=obj['tree'].encode();chains=obj['ecpp']
    from BigPrime import PrimeRegistry
    @lru_cache(None)
    def reg(p):return (str(p) in chains and PrimeRegistry({str(p):chains[str(p)]})(p)) or base(p)
    left=[]
    def observe(i,d,st):
        rows=dict(st.exact);target={19:30,g['T']:2,g['Q']:2,C:4,A:6,U:rows[U]};assert rows==target and not st.ban and not st.present;left.append(rows[U]);
    r=V.verify_summary(seed,b.decode(),registry=reg,collect_open=False,open_selector=observe);assert sorted(left)==sorted(set(left)) and set(left)<={10,12} and r.open_leaves==len(left) and r.proved==(not left)
    if create:(D/'H2Grid.json.gz').write_bytes(gzip.compress(json.dumps({'tree':b.decode(),'ecpp':chains},separators=(',',':')).encode(),mtime=0))
    print(json.dumps(dict(key=[19,30],f=2,h=2,status='OPEN' if left else 'PROVED',kind='EXACT_SECOND',closed=r.closed_leaves,open=r.open_leaves,remaining_CAU=[[4,6,x] for x in sorted(left)],sha256=sha256(b).hexdigest())),flush=True)
if __name__=='__main__':verify(sys.argv[1:]==['--build'])
