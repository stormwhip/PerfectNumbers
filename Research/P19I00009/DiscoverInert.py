"""Search cached candidates for InertEuler.py; all accepted data replays without a cache."""
import argparse
from functools import cache
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from InertEuler import (ANCHOR, BOUND, R1930, SECOND, T, PrimeRegistry,
                         arithmetic, check, inert, length_cap, load_registry,
                         prime64, scope, verify, vp)

BASELINE = {
    2: [6],
    12: [2,4,6,8,10,12,14,16,18,22,24,26,28,30,32,34,36,38,40,42,44,48,50,52,54,58,60,64,66,70,72,78],
    18: [1,2,4,6,8,9,10,12,13,14,16,18,20,22,24,26,28,32,34,48],
}
H6 = {2: [2,4,6,8,10,12,20,24,26,28,30,36,40,42], 16: [16,18], 22: [2,4,6,8,10,12,16]}
H6_I = {16: [6,10,36,40,42,46,48], 18: [4,6,10]}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache', type=Path, nargs='+', required=True)
    p.add_argument('--output', type=Path, required=True)
    a=p.parse_args()
    book={}; pool=set(); rows={}; base=load_registry(R1930/'Registry.json')
    for d in a.cache:
        assert d.is_dir(), d
        for path in sorted(d.glob('P*.json')):
            data=json.loads(path.read_bytes())
            if isinstance(data,dict): book.update(data.get('ecpp',{}))
        for pattern in ('*.factors','*.primes','*.allow'):
            for path in sorted(d.glob(pattern)):
                pool.update(int(x) for x in path.read_text(encoding='ascii').split() if x.isdigit() and int(x)>2)
        for pattern in ('*.fdb.json', '*_*.json'):
            for path in sorted(d.glob(pattern)):
                data=json.loads(path.read_bytes())
                if isinstance(data,dict): pool.update(int(x) for x,_ in data.get('factors',[]))
        # Existing historical exact seeds are search coordinates, not coverage claims.
        for path in sorted(d.glob('KGe*.seed')):
            k=[]
            for line in path.read_text(encoding='ascii').splitlines():
                if line.startswith('exact '): k.append(tuple(map(int,line.split()[1:])))
            if len(k)==len(dict(k)) and len(k)>=6 and dict(k).get(T)==2 and dict(k).get(SECOND[2])==6:
                v=dict(k); z=v.get(ANCHOR); q={2:719850697,16:187304926621,22:47}.get(z)
                if q in v and v[q] in H6[z] and (z!=16 or v.get(137) in H6_I[v[q]]):
                    rows.setdefault(tuple(sorted(k)),path.stem)
    pool.update(map(int, book));pool=sorted(pool,reverse=True)
    @cache
    def prime(r):
        return prime64(r) if r<2**64 else base(r) or str(r) in book and PrimeRegistry({str(r):book[str(r)]})(r)
    queries=[(f,h) for f,hs in BASELINE.items() for h in hs]
    queries.extend((2,6,z,e) for z,es in H6.items() for e in es)
    queries.extend((2,6,16,e,i) for e,is_ in H6_I.items() for i in is_)
    print('candidate primes/integers',len(pool),'chains',len(book),'historical deep seeds',len(rows),flush=True)
    proof=[]; cold=[]; counters={}
    for name,rr in [(k,scope(*k)) for k in queries]+[(name,dict(row)) for row,name in rows.items()]:
        data=arithmetic(rr)
        if data is None: continue
        X,blocks,O,D,eu=data
        lim=length_cap(BOUND//X)
        # Pull the small common gcd from every historical source. Divisibility
        # and all arithmetic below are checked without the discovery cache.
        w=[r for r,e in rr.items() if inert(r,lim) and vp(O,r)<e]
        w.extend(r for r in pool if r>lim and D%r==0 and vp(D,r)%2 and inert(r,lim) and prime(r))
        if not w:continue
        if not all(prime(r) for r in rr):continue
        res=check(rr,w,prime)
        counters[res['reason']]=counters.get(res['reason'],0)+1
        if res['closed']:
            print('closed',name,w,res,flush=True)
            if isinstance(name,tuple):proof.append({'scope': name, 'witnesses': list(map(str,w))})
            else:cold.append({'name':name,'rows':list(rr.items()),'witnesses':list(map(str,w))})
        elif isinstance(name,tuple): print('open',name,[str(r) for r in w],res,flush=True)
    if proof:
        used={str(q) for r in proof for q in [*scope(*r['scope']), *map(int,r['witnesses'])] if q>=2**64 and not base(q)}
        a.output.write_text(json.dumps({'rows':proof,'ecpp':{q:book[q] for q in sorted(used)}},sort_keys=True)+'\n',encoding='ascii')
        verify(a.output)
    if cold:
        used={str(q) for r in cold for q in [*(p for p,_ in r['rows']), *map(int,r['witnesses'])] if q>=2**64 and not base(q)}
        a.output.with_suffix('.deep.json').write_text(json.dumps({'rows':cold,'ecpp':{q:book[q] for q in sorted(used)}},sort_keys=True)+'\n',encoding='ascii')
    print(json.dumps({'closed_named_scopes':len(proof),'deep_conditional':len(cold),'checks':counters}),flush=True)

if __name__=='__main__':main()
