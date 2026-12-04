"""Certified per-prefix forced roots and single-owner exact outgoing forests."""
import sys,json,gzip
from functools import cache
from math import gcd,prod
from pathlib import Path
HERE=Path(__file__).resolve().parent; R=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/'Low'));import Exact as E;import Refine
C=E.C;B=E.B;DATA=E.F/'certs'; axes=sorted([int(z) for z,c in E.frozen['12']['factors']],reverse=True)[:3]
rec=json.loads((HERE.parent/'Low/Prefix.json').read_bytes())['12'];prefix=[(b,i,j,k) for b in rec for i,j,rr in rec[b] for k in Refine.unpack(rr)]
PACK=json.loads(gzip.decompress((R/'FinalNight2400/LowSeven/Low18.json.gz').read_bytes()));head=32
certs=dict(E.chains);certs.update(PACK['ecpp']); arc={}; allprimes=set()
for row in [r['best_forest'] for r in E.frozen.values() if 'best_forest' in r]+list(PACK['cases'].values())+[json.loads((DATA/'Closed718_h8.json').read_bytes())]:
    certs.update(row.get('ecpp',{}));allprimes.update(map(int,row['roots']));
    for y,z in row['owners']:
        y,z=int(y),int(z);allprimes.update([y,z]);arc.setdefault(z,set()).add(y)
@cache
def prime(q):return E.V.prime_proof(q,certs)
ps=E.V.PS; allprimes=sorted(z for z in allprimes if prime(z)); allbig=[q for q in allprimes if q>ps[-1]]
@cache
def harvest(z,j):
    n=C.sig_odd(z,j);ans=[]
    for q in [*ps,*allbig]:
        if n%q==0:
            ans.append(q)
            while n%q==0:n//=q
        if n==1:break
    if n>1 and prime(n):ans.append(n)
    return ans

def build(b,i,j,k):
    pres,ban=E.BRANCHES[b];fixed=[(7,18),(E.P,12),*zip(axes,[i,j,k])];s=C.State(fixed,present=pres,absent=ban); roots=sorted((set(pres)|{q for z,f in fixed for q in harvest(z,f)})-s.rows.keys());o=[];active=set(roots);layer=roots
    for depth in range(10):
        nxt=[]
        for z in sorted(layer,reverse=True):
            for y in sorted(arc.get(z,())):
                if y not in active and y not in s.rows and y not in s.bad and s.D%y:
                    active.add(y);o.append((y,z));nxt.append(y)
        layer=nxt
        if not layer:break
    return s,roots,o

def main():
    out=[]
    for b,i,j,k in prefix:
        s,roots,o=build(b,i,j,k);C.validate_forest(s,roots,o,head,prime);v=C.Forest(s,roots,o,head).lower()[0];out.append([b,i,j,k,len(roots),len(o),E.V.floor10(v)]);
        if len(out)%10==0:print(len(out),sum(x[-1]>=2401 for x in out),'latest',out[-1],flush=True)
    (HERE/'scan.json').write_text(json.dumps(out));print('done',flush=True)
if __name__=='__main__':main()
