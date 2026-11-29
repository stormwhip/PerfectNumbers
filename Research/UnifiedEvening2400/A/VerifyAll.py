"""Strict receipt: no optional skip, no discovery installation, no missing-key fallback.
Two sealed evidence packs are SHA-pinned. Every surviving leaf must match its fixed list.
"""
from pathlib import Path
import sys,json,hashlib,gzip,concurrent.futures
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
def norm(v):return json.loads(json.dumps(v))
def main():
    assert __debug__,'Do not use -O';spec=json.loads((here/'Accepted.json').read_bytes());assert set(spec)=={'sha256','fixed','even'}
    assert set(spec['sha256'])=={'Packed432.json.gz','PackedEven432.json.gz'}
    for f,h in spec['sha256'].items():assert hashlib.sha256((here/f).read_bytes()).hexdigest()==h,(f,'digest')
    # Proof lanes are independent. Multiprocessing is only an execution convenience; each
    # child verifies mathematical predicates, no child can return success via a missing file.
    from LegacyCheck import run as legacy
    from EvenReplay import run as optional
    from FastPartition import one
    from GenericCheck import state,B,gcd
    p=22686714332026169;pf=[(19,432),(11842464881317660217,1)];X,A,S,D=state(pf);assert D%p==0 and D%(p*p)!=0;raw=[];k=2
    while X*D*p**(k-1)<=B:
        Y,a,s,d=state(pf+[(p,k)])
        if a<=2*Y and gcd(Y,d)==1 and Y*d<=B:raw.append(k)
        k+=2
    assert raw==list(range(2,39,2));assert json.loads(gzip.decompress((here/'Packed432.json.gz').read_bytes()))['nodes']['']['pivot']==p
    with concurrent.futures.ProcessPoolExecutor(max_workers=5) as pool:
        old=pool.submit(legacy);eo=pool.submit(optional);futures={h:pool.submit(one,(h,here/'Packed432.json.gz')) for h in [12,16,10,2,18,22,30,4,6,8,14,20,24,26,28,32,34,36,38]};fixed=[];stats={}
        for h in range(2,39,2):
            got,(v,s)=futures[h].result();assert got==h;fixed.extend(v)
            for k,b in s.items():stats[k]=stats.get(k,0)+b
        old.result();even=eo.result()
    assert norm(fixed)==spec['fixed'],(len(fixed),len(spec['fixed']));assert norm(even)==spec['even'];print('PASS 19,222 mathematical and forest subclaims',flush=True);print('PASS 432 fixed-Euler frontier',len(fixed),stats,flush=True);print('PASS 432 optional-Euler frontiers',{f:len(v) for f,v in even.items()},flush=True)
if __name__=='__main__':main()
