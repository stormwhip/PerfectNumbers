"""Recheck the newly grafted stock trees and intersect them with the separate 44 price proofs."""
import gzip,json,hashlib,sys,re
from pathlib import Path
from functools import cache
sys.path.insert(0,str(Path(__file__).resolve().parent));from Stock import ROOT,D,verify_summary,S,T
from BigPrime import PrimeRegistry,prime64

def run(version=''):
    assert version in ('','2','3')
    oldtree=json.loads(gzip.decompress((D/'H6Grid.json.gz').read_bytes()));old=json.loads((D/'H6Receipt.json').read_bytes());add=json.loads(gzip.decompress((D/f'H6Overlay{version}.json.gz').read_bytes()));rec=json.loads((D/f'H6Overlay{version}Receipt.json').read_bytes());assert old['sha256']==hashlib.sha256(oldtree['tree'].encode()).hexdigest()==add['base_sha256']==rec['base_tree_sha256'];pool={}
    for f in [ROOT/'Registry.json',*ROOT.glob('F2H*/*Registry.json'),*ROOT.glob('F2H8/Satellite/*Registry.json'),ROOT/'F2H8/Satellite/U10Owners.json',D/'UsedOwners.json',D/'H1Owners.json',D/'Registry.json',D/'C2Registry.json']:pool.update(json.loads(f.read_bytes()).get('ecpp',{}))
    pool.update(oldtree['ecpp']);pool.update(add['ecpp'])
    @cache
    def prime(u):return prime64(u) if u<2**64 else str(u) in pool and PrimeRegistry({str(u):pool[str(u)]})(u)
    pairs={(int(a),p,e) for a,(p,es) in old['remaining'].items() for e in es};assert len(pairs)==176;covered=set()
    for k,tree in add['pairs'].items():
        a,e=map(int,re.fullmatch(r'KGe(\d+)x(\d+)',k).groups());p=old['remaining'][str(a)][0];ij=(a,p,e);assert ij in pairs-covered and hashlib.sha256(tree.encode()).hexdigest()==rec['closed_pairs'][k]
        seed=f'V22SEED1\nbound 2400\nexact 19 30\nexact {T} 2\nexact {S[2]} 6\nexact 43534329360652033 {a}\nexact {p} {e}\n';v=verify_summary(seed,tree,registry=prime,depth_limit=254,collect_open=False);assert v.proved and not v.open_leaves;covered.add(ij)
    assert pairs-covered=={(int(a),p,e) for a,(p,es) in rec['remaining'].items() for e in es};price=set(map(tuple,json.loads((ROOT/'LeadCells/ManyH6Cases.json').read_bytes())));assert len(price)==44 and price<=pairs
    remaining=pairs-(price|covered);axes=[]
    if version=='2':
        for a in (6,8):
            pkt=json.loads(gzip.decompress((D/f'H6E{a}.json.gz').read_bytes()));pool.update(pkt['ecpp']);prime.cache_clear();seed=f'V22SEED1\nbound 2400\nexact 19 30\nexact {T} 2\nexact {S[2]} 6\nexact 43534329360652033 {a}\n';v=verify_summary(seed,pkt['tree'],registry=prime,depth_limit=255,collect_open=False);assert v.proved and not v.open_leaves;axes.extend(t for t in remaining if t[0]==a)
    if version=='2':
        from PairPrice import vp,B,prod
        r=1932209;fixed={19:30,T:2,S[2]:6,43534329360652033:1};assert all(prime(q) for q in (*fixed,r)) and r not in fixed;out=prod((q**(e+1)-1)//(q-1) for q,e in fixed.items());assert vp(out,r)==1 and sum(e%2 for e in fixed.values())==1
        limit=B//prod(q**e for q,e in fixed.items());assert r>limit.bit_length()+1
        # Strip the 2-Sylow component. The remaining odd part has no prime divisor <= the affordable order.
        odd=(r-1)//((r-1)&-(r-1));assert all(odd%u for u in range(3,limit.bit_length()+2,2));assert fixed[43534329360652033]==1;axes.extend(t for t in remaining if t[0]==1)
        other=json.loads(gzip.decompress((D/'H6NoOrder.json.gz').read_bytes()));pool.update(other['ecpp']);prime.cache_clear()
        for case in other['rows'].values():
            rr=dict(case['exact']);r=case['r'];assert len(rr)==len(case['exact']) and r not in rr and sum(e%2 for e in rr.values())==1 and all(e>0 and prime(q) and (not e%2 or q%4==e%4==1) for q,e in rr.items()) and prime(r);length=(B//prod(q**e for q,e in rr.items())).bit_length()+1;assert r>length and not any((r-1)%j==0 for j in range(3,length+1,2));v=vp(prod((q**(e+1)-1)//(q-1) for q,e in rr.items()),r);assert v%2 and (length,v)==(case['cap_length'],case['v']);axes.extend((a,p,e) for a,p,e in remaining if rr.items()<={19:30,T:2,S[2]:6,43534329360652033:a,p:e}.items())
        graft=json.loads(gzip.decompress((D/'H6Extra.json.gz').read_bytes()));assert graft['prior']==rec['packet_sha256'];pool.update(graft['ecpp']);prime.cache_clear()
        for name,tree in graft['trees'].items():
            a,e=map(int,re.fullmatch(r'KGe(\d+)x(\d+)',name).groups());p=old['remaining'][str(a)][0];ij=a,p,e;assert ij in pairs-covered;seed=f'V22SEED1\nbound 2400\nexact 19 30\nexact {T} 2\nexact {S[2]} 6\nexact 43534329360652033 {a}\nexact {p} {e}\n';v=verify_summary(seed,tree,registry=prime,depth_limit=254,collect_open=False);assert v.proved and not v.open_leaves;axes.append(ij)
        pair=json.loads(gzip.decompress((D/'H6E12S6.json.gz').read_bytes()));a,p,e=12,80636227929705821777,6;assert (a,p,e) in pairs;seed=f'V22SEED1\nbound 2400\nexact 19 30\nexact {T} 2\nexact {S[2]} 6\nexact 43534329360652033 {a}\nexact {p} {e}\n';assert pair['seed']==seed;pool.update(pair['ecpp']);prime.cache_clear();v=verify_summary(seed,pair['tree'],registry=prime,depth_limit=254,collect_open=False);assert v.proved and v.closed_leaves==3;axes.append((a,p,e))
        pair=json.loads(gzip.decompress((D/'H6E18S12.json.gz').read_bytes()));a,p,e=18,8311788152537,12;assert (a,p,e) in pairs;seed=f'V22SEED1\nbound 2400\nexact 19 30\nexact {T} 2\nexact {S[2]} 6\nexact 43534329360652033 {a}\nexact {p} {e}\n';assert pair['seed']==seed;pool.update(pair['ecpp']);prime.cache_clear();v=verify_summary(seed,pair['tree'],registry=prime,depth_limit=254,collect_open=False);assert v.proved and v.closed_leaves==178;axes.append((a,p,e))
        from Hybrid import run as hybrid
        axes.extend(hybrid(a,e) for a,e in ((4,1),(18,1)))
        axes.extend(hybrid(a,e,True) for a,e in ((4,6),(12,12),(12,1),(16,1),(10,6)))
        a,p,e=2,719850697,1;fixed={19:30,T:2,S[2]:6,43534329360652033:a,p:e};out=prod((t**(b+1)-1)//(t-1) for t,b in fixed.items());ss=(3,7,13,43,139,369913,181,499,15901,38167,38239,418699);assert vp(out,3)==2 and all(prime(t) and out%t==0 and t not in fixed for t in ss);base={**fixed,**{t:2 for t in ss}}
        for t in (3,7):
            rr={**base,t:4};assert prod((t**(b+1)-1)//(t-1) for t,b in rr.items())>2*prod(t**b for t,b in rr.items())
        assert vp(out*57,3)==3;axes.append((a,p,e))
        for a,e in ((12,2),(12,4),(12,10)):
            p=old['remaining'][str(a)][0];pkt=json.loads(gzip.decompress((D/f'KGe{a}x{e}Native.json.gz').read_bytes()));seed=f'V22SEED1\nbound 2400\nexact 19 30\nexact {T} 2\nexact {S[2]} 6\nexact 43534329360652033 {a}\nexact {p} {e}\n';assert pkt['seed']==seed;pool.update(pkt['ecpp']);prime.cache_clear();v=verify_summary(seed,pkt['tree'],registry=prime,depth_limit=254,collect_open=False);assert v.proved;axes.append((a,p,e))
        from Many import check as multi
        for c in json.loads((ROOT/'LeadCells/AllH6Cases.json').read_bytes()):
            a,p,e=int(c['a']),int(c['r']),int(c['e']);assert (a,p,e) in pairs;extras=list(map(int,c['hints']));ts=list(map(int,c['targets']));assert all(prime(q) for q in extras+ts);floor=multi(a,p,e,ts,extras);print('four-target',a,p,e,floor,flush=True);axes.append((a,p,e))
    axes=sorted(set(axes)&remaining);remaining-=set(axes);print('REMAIN',len(remaining));print(json.dumps(dict(stock=len(covered),priced=len(price),overlap=len(covered&price),axis_add=axes,remaining=sorted(remaining))))
if __name__=='__main__':run(*sys.argv[1:])
