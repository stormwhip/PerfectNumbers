"""Discovery only. Scan large-pivot children with the frozen integer leaf rule.
Optional --fetch probes public factor hints for a bounded set of cyclotomic blocks.
The resulting packet, not this online program, is checked by CrossKeys2400/Verify.py.
"""
import argparse, gzip, json, sys, time, subprocess, os
from pathlib import Path
from functools import cache
from math import prod
import sympy as sp
H=Path(__file__).resolve().parent; R=H.parents[1]
sys.path.insert(0,str(R/'Research/CrossKeys2400'))
import Verify as V
sys.set_int_max_str_digits(0)
Q=V.PIVOTS[11,18]; Z={1:278218153,2:24971188701246393499693}
BASE={1:[5,31,70911041,278218153],2:[3,79,17881,353461951,Z[2]]}
@cache
def cyclo(z,d):return (z**d-1)//prod(cyclo(z,e) for e in sp.divisors(d)[:-1])
def dump(p,data):
    temp=p.with_suffix('.tmp');temp.write_text(json.dumps(data,indent=1)+'\n');os.replace(temp,p)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--fetch',action='store_true');ap.add_argument('--cache',type=Path,required=True);ap.add_argument('--gp');ap.add_argument('--out',type=Path,required=True);a=ap.parse_args();hints=(json.loads(gzip.decompress(a.cache.read_bytes())) if a.cache.suffix=='.gz' else json.loads(a.cache.read_text())) if a.cache.exists() else {};assert not a.fetch or a.cache.suffix!='.gz';import requests
    session=requests.Session(); rows=[]; claims={}; subjects=set(); t=time.process_time(); wall=time.monotonic()
    for f,z in Z.items():
        r=[(11,18),(Q,f)]; ds,ta=V.children(r,z);cases={}
        for k in ds:
            rs=r+[(z,k)]; X,D,*_=V.state(rs);roots=set(BASE[f])-{z};
            for d in sp.divisors(k+1)[1:]:
                n=cyclo(z,d); key=str(n)
                if key not in hints and a.fetch:
                    try:
                        rep=session.get('https://factordb.com/api',params={'query':key},timeout=8);rep.raise_for_status();hints[key]=[int(x) for x,_ in rep.json()['factors']];dump(a.cache,hints)
                    except (requests.RequestException,ValueError,KeyError):pass
                for p in hints.get(key,[])+[n]:
                    if D%p==0 and sp.isprime(p):roots.add(p)
            roots=sorted(p for p in roots if D%p==0);lb=V.independent_leaf(rs,roots,3);floor=V.floor10(lb); rows.append([f,k,floor]);print(f,k,floor,flush=True)
            if lb>V.B:
                # Greedily keep only sufficient roots to limit verification cost.
                for p in sorted(roots,key=lambda p:-len(str(p))):
                    trial=[u for u in roots if u!=p];v=V.independent_leaf(rs,trial,3)
                    if v>V.B:roots=trial;lb=v
                cases[str(k)]={'method':'leaf','roots':roots,'head':3,'floor':V.floor10(lb)};subjects.update(roots+[z]);
        if cases:claims[str(f)]={'method':'split','pivot':z,'cases':cases,'tail':ta} if len(cases)==len(ds) else {'method':'partial_split','pivot':z,'domain':ds,'cases':cases,'tail':ta}
    dump(a.out.with_suffix('.scan.json'),{'rows_f_k_floor':rows,'cpu':time.process_time()-t,'wall':time.monotonic()-wall});book={}
    if a.gp and claims:
        for p in sorted(subjects):
            if p<2**64:continue
            v=subprocess.run([a.gp,'-fq'],input=f'default(parisizemax,1500000000)\nprint(primecert({p}))\n',capture_output=True,text=True,check=True);book[str(p)]=json.loads(v.stdout.strip());assert book[str(p)]
        a.out.write_bytes(gzip.compress(json.dumps({'key':[11,18],'claims':claims,'ecpp':book}).encode(),mtime=0))
if __name__=='__main__':main()
