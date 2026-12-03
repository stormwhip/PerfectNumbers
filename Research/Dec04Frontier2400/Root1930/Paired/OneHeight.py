"""Small portable one-height native certificates and their precise original premises."""
import sys,json,gzip,runpy,re
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
D=Path(__file__).resolve().parent;W=D/'Work';G=runpy.run_path(str(D/'Leaves.py'));M=G['M'];V=M['Verify'];p=43534329360652033

def verify(e,build=False):
    assert __debug__ and e>0;f=D/f'H6E{e}.json.gz';base=G['registry']();chains={};s=M['seed'](2,6)+f'exact {p} {e}\n'
    if build:
        if e==20:b=(W/'KO6E20Patch.v22').read_text().encode()
        else:
            q,dom,tail=json.loads((W/'KOwnerDomains.json').read_bytes())[str(e)];B,state=V._seed(s,base);lines=['V22CERT1',f'split {q}'];
            for child in V._split(state,V._arithmetic(state),q,B):
                x=dict(child.exact)[q];a=V._arithmetic(child)
                if a.conflict:lines+=['conflict']
                elif a.x*a.d>B:lines+=['size']
                elif a.sigma>2*a.x:lines+=['over']
                else:
                    cand=[]
                    for suffix in ('','Repair','Final','RepairFast','RepairPrice'):
                        tr=W/f'KGe{e}x{x}{suffix}.v22'
                        if tr.exists():
                            rr=tr.read_text().splitlines()
                            if rr and 'open' not in rr:cand.append(rr[1:])
                    if not cand:raise ValueError(('unclosed exact daughter',e,q,x))
                    lines+=min(cand,key=len)
            b=('\n'.join(lines)+'\n').encode()
        nums=set(re.findall(rb'\b\d{20,}\b',b));
        for x in W.glob('P[0-9a-f]?????????????.json'):chains.update({k:v for k,v in json.loads(x.read_bytes())['ecpp'].items() if k.encode() in nums})
    else:obj=json.loads(gzip.decompress(f.read_bytes()));b=obj['tree'].encode();chains=obj['ecpp']
    from BigPrime import PrimeRegistry
    @lru_cache(None)
    def reg(q):return (str(q) in chains and PrimeRegistry({str(q):chains[str(q)]})(q)) or base(q)
    r=V.verify_summary(s,b.decode(),registry=reg,depth_limit=255,collect_open=False);assert r.proved and not r.open_leaves
    if build:f.write_bytes(gzip.compress(json.dumps({'tree':b.decode(),'ecpp':chains},separators=(',',':')).encode(),mtime=0))
    print(json.dumps(dict(key=[19,30],f=2,h=6,pivot=p,exponent=e,closed=r.closed_leaves,open=0,sha256=sha256(b).hexdigest())),flush=True)
if __name__=='__main__':verify(int(sys.argv[1]),sys.argv[2:]==['--build'])
