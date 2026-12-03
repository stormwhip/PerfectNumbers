"""Cold accept disjoint improvements under the four still-open second cells."""
import sys,json,gzip,runpy,re
from hashlib import sha256
from pathlib import Path
D=Path(__file__).resolve().parent;H=D.parent;M=runpy.run_path(str(H/'Replay.py'));F=runpy.run_path(str(H/'F2H2/Check.py'));Q=M['SECOND'][2];T=M['T'];C=F['C']; A=F['A']; owner=8963787836353415637991029875171191483307792905635833452727307761295970280367062227229720668392295607964723708608618435732655939913;piv={1:1368002308501049720943852205382042557991811143693371561411789,2:owner,4:147136328051,6:43534329360652033}
from functools import lru_cache
from BigPrime import prime64
@lru_cache(None)
def registry():
    paths={H/'Registry.json',*(H/'F2H10').glob('*Registry.json'),*(H/'F2H2').glob('*Registry.json'),*(H/'F2H8/Satellite').glob('*Registry.json'),H/'F2H8/Satellite/U10Owners.json',D/'Registry.json',D/'C2Registry.json',H/'F2H6/RouteRegistry.json'}
    # Validate each *used* ECPP chain with stock arithmetic; unrelated chains need not be replayed.
    from BigPrime import PrimeRegistry
    paths.update(D.glob('UsedOwners.json')); chains={}
    for path in sorted(paths):
        data=json.loads(path.read_bytes()); assert data['schema']=='V22ECPP1'; chains.update(data['ecpp'])
    @lru_cache(None)
    def reg(p):
        if p<2**64:return prime64(p)
        k=str(p);return k in chains and PrimeRegistry({k:chains[k]})(p)
    return reg
def verify():
    assert __debug__;reg=registry(); assert all(reg(x) for x in piv.values()); closed={}; result={};receipt=[]
    for h,p in piv.items():
        prefix=[(19,30),(T,2),(Q,h)]+([(C,2)] if h==2 else []);assert all(reg(x) for x,e in prefix)
        sig=sum(prefix[-1][0]**i for i in range(prefix[-1][1]+1)); assert sig%p==0 and sig%p**2!=0
        dom,tail=M['kids'](prefix,p); old={1:{14,18},2:set(),4:{72,74},6:set()}[h];closed[h]=set()
        for path in sorted((D/'Leaves').glob(f'H{h}E*.gz')):
            e=int(re.fullmatch(r'H\d+E(\d+)\.gz',path.name).group(1));assert e in dom and e not in old|closed[h]; data=gzip.decompress(path.read_bytes());s=M['seed'](2,h)+(f'exact {C} 2\n' if h==2 else '')+f'exact {p} {e}\n';r=M['Verify'].verify_summary(s,data.decode(),registry=reg,collect_open=False);assert r.proved and r.open_leaves==0;closed[h].add(e); receipt.append([h,e,r.closed_leaves,sha256(data).hexdigest()]);
        result[h]=dict(pivot=p,prefix=prefix,raw_tail=tail,domain=dom,already=sorted(old),closed=sorted(closed[h]),remaining=sorted(set(dom)-old-closed[h]));assert result[h]['remaining']
    print(json.dumps(dict(key=[19,30],first=2,kind='PARTIAL_SUBCELLS',fibers=result,proofs=receipt),sort_keys=True))
if __name__=='__main__':verify()
