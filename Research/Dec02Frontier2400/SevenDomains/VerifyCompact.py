"""Shared local factors: prune compulsory roots with full one-root sigma prices.

Each scan preserves the whole original pivot certificate and prices only retained
cells. Factoring hints are an optimization; all nodes checked on cold replay.
"""
import argparse, gzip, json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from DomainCore import B, Fact, State, floor10, odd, parent_rows, prime64, sieve, strip, val, must
from ForestCore import make_checker
from DomainCore import HERE, input_tags
from hashlib import sha256


def scoped(name):
    must(Path(name).name==name,'scoped name')
    return HERE/name


def load(path):
    raw=path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix=='.gz' else raw)


def save(path,d):
    path.write_bytes(gzip.compress(json.dumps(d,separators=(',',':')).encode(),mtime=0))


def data():
    p=HERE/'Domains.json'
    must(sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='46411fc32a9368db0b872e52a0a05d0ff9427ca42bda9bda984ee67a5dceb176','domain package hash mismatch')
    r=load(p)['records']; must(set(r)==set(input_tags()),'scope mismatch')
    return r
from math import gcd, prod


def prices(st,roots,head=128):
    root_mass=prod(p**val(st.D,p) for p in roots)
    base=st.X*st.D//root_mass
    room=B//base
    # All anonymous S factors supported on D or fixed rows are stripped. The
    # remaining factor valuations add across distinct source rows.
    U=st.X*st.D
    floors=[]; special=[]
    for p in roots:
        h=val(st.D,p)
        def l(step):
            e = h+((1 if step==4 else 0)-h)%step
            low=room+1; seen=0
            while seen<head:
                x=p**e
                if x>=low: break
                if st.good(p,e):
                    seen+=1
                    co=strip(odd(p,e),U)
                    low=min(low,x*co)
                e+=step
            return min(low,p**e)
        floors.append(l(2)); special.append(None if p%4!=1 or st.fixed_euler else l(4))
    w=prod(floors)
    return base*min([w]+[w//f*s for f,s in zip(floors,special) if s is not None])


def verify(file,d,target_filter=None):
    got=load(file); ps=got['primes']; ck=make_checker(got.get('ecpp',{}))
    must(all(ck(p) for p in ps),'unproved trial factors')
    must(type(got['head']) is int and 1<=got['head']<=1024,'invalid head')
    must(type(got['sieve']) is int and 3<=got['sieve']<=100_000 and len(ps)==len(set(ps)),'invalid factor bank')
    small=tuple(p for p in sieve(got['sieve']) if prime64(p)); F=Fact(set(small)|set(ps)); seen=set(); nums=[]
    used=set()
    for t,h,ex in got['wins']:
        if target_filter is not None and t!=target_filter: continue
        r=d[t]; key=(t,h)
        must(key not in seen and h in r['ordinary']+r['Euler'],'cell scope',key)
        seen.add(key)
        s=State(parent_rows(t)+[(r['pivot'],h)])
        must(not s.conflict,'retained row inconsistent',key)
        roots,_=F.split(s.D)
        used.update(roots)
        n=prices(s,roots,got['head']); must(n>B and floor10(n)==ex,'non-strict',key)
        nums.append(ex)
    print(f'PASS {file.name}: {len(seen)} distinct strict cells over {len({t for t,h in seen})} parents; floor bounds',min(nums,default=None),max(nums,default=None),flush=True)
    return seen,used


def generate(file,d,args):
    factors=set(args.extra); ecpp={}
    for name in args.prime_bank:
        x=load(scoped(name)); ch=x.get('ecpp',{}); ck=make_checker(ch)
        members=set(x.get('primes',()))|set(map(int,ch))
        must(all(ck(n) for n in members),'external prime bank replay')
        ecpp.update(ch); factors.update(members)
    if args.bank:
        from VerifyBatch import donor_sets
        _,_,bank,chains,_=donor_sets()
        factors.update(p for p in bank if p<2**64 and prime64(p))
    small=set(sieve(args.limit)); fs=Fact(small|factors)
    records=[]; ranks=[]; best=0; count=0; used=set(); omit=set()
    for name in args.omit:
        x=load(scoped(name))
        omit.update((t,h) for t,h,_ in (x['wins'] if 'wins' in x else [v for g in x['shared'] for v in g['targets']]))
    cutoff=min(datetime.now(timezone.utc)+timedelta(seconds=args.seconds),datetime.fromisoformat('2026-12-02T07:10:00+08:00'))
    cells=sorted([(tag,h) for tag,r in d.items() for h in r['ordinary']+r['Euler'] if (tag,h) not in omit],key=lambda x:-(x[1]*d[x[0]]['pivot'].bit_length()))
    if args.par:
        cells=[(t,h) for t,h in cells if t==args.par]
    for t,h in cells:
        if datetime.now(timezone.utc)>=cutoff: break
        r=d[t]; s=State(parent_rows(t)+[(r['pivot'],h)]); roots,_=fs.split(s.D)
        n=prices(s,roots,args.head); f=floor10(n); ranks.append((t,h,f)); count+=1
        best=max(best,f)
        if n>B:
            records.append((t,h,f)); used.update(roots); print('WIN',t,h,f,flush=True)
        if not count%100: print('scored',count,'strict',len(records),'max',best,flush=True)
    save(file,dict(primes=sorted((factors-small)&used),sieve=args.limit,head=args.head,wins=records,ecpp={k:v for k,v in ecpp.items() if int(k) in used}))
    scoped(file.name+'.ranks.json').write_text(json.dumps(ranks),encoding='utf-8')
    print('total',count,len(records),best,flush=True)


def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--generate',action='store_true'); a.add_argument('--bank',action='store_true')
    a.add_argument('--name',default='Compact45.json.gz'); a.add_argument('--seconds',type=int,default=600)
    a.add_argument('--head',type=int,default=128); a.add_argument('--limit',type=int,default=50000)
    a.add_argument('--extra',type=int,nargs='*',default=()); a.add_argument('--par',default='')
    a.add_argument('--prime-bank',nargs='*',default=()); a.add_argument('--omit',nargs='*',default=())
    args=a.parse_args(); d=data(); path=scoped(args.name)
    if args.generate: generate(path,d,args)
    else: verify(path,d)

if __name__=='__main__': main()
