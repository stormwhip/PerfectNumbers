"""Discovery-only WSL bank; packs only certified primes/arcs into local proof."""
import sys,json,gzip
from pathlib import Path
from functools import cache
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE));import Build as G
C=G.C; B=G.B; R=G.R;sys.path.insert(0,str(R/'AstraFinalAfternoon2400/Overnight1116'));import DiscoverForests as D
D.ECPP=R/'NightOrder/ECPP'
@cache
def prime(q):return G.prime(q) or D.PC.isprime(q)
@cache
def bank(z,j):
    n=C.sig_odd(z,j);got=set()
    for d in range(2,j+2):
        if (j+1)%d==0:
            for q in D.BANK.lookup(f'{z} {d}'):
                if q>2 and n%q==0 and prime(q):got.add(q)
    for q in got:
        while n%q==0:n//=q
    if n>1 and prime(n):got.add(n)
    return got

def run():
    report=[];certs={};edges={};extra={}; sv=HERE/'State.json'
    for ix,(b,i,j,k) in enumerate(G.prefix):
        s,roots,o=G.build(b,i,j,k); fixed=list(s.rows.items()); roots=sorted(set(roots)|{q for z,e in fixed for q in bank(z,e) if q not in s.rows and q not in s.bad and s.D%q==0})
        # Reroot additional compelled vertices (G.build already discards every old edge landing in D).
        best=0;pick=None
        for it in range(15):
            F=C.Forest(s,roots,o,G.head,record=True);v,mark=F.lower()
            if v>best:best=v;pick=o.copy()
            if v>B:break
            choices={}
            for z,e,c in F.witness(mark):
                if c<=1:continue
                for q in sorted(bank(z,e)):
                    if q not in F.V and q not in s.rows and q not in s.bad and s.D%q:choices.setdefault(q,z)
            if not choices:break
            o=o+list(choices.items())
        C.validate_forest(s,roots,pick,G.head,prime); codes=[]
        for q,z in pick:
            if (q,z) not in edges:edges[q,z]=len(edges)
            codes.append(edges[q,z])
        report.append([b,i,j,k,roots,codes,G.E.V.floor10(best),best>B]);print(ix+1,report[-1][:4],report[-1][-2:], 'closed',sum(rr[-1] for rr in report),flush=True)
        if (ix+1)%5==0 or ix+1==len(G.prefix):
            book={str(q):D.PC.cert[str(q)] for q in {q for a in report for q in a[4]}|{x for yz in edges for x in yz} if str(q) in D.PC.cert and str(q) not in G.certs};sv.write_text(json.dumps({'head':G.head,'arcs':list(edges),'states':report,'extra':book},separators=(',',':'))+'\n')
if __name__=='__main__':run()
