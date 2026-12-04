"""Offline exact checker. Compares independent (two-state) forest value against generator bits."""
import sys,json,math,gzip
from pathlib import Path
from functools import cache
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'Low'));import Check as L
from math import prod,gcd
A=877121779867765511;Y=388940209901;B=L.B;J=lambda n:json.loads((H/n).read_bytes());ext=J('Extra.json');pock=J('Pock.json') if (H/'Pock.json').exists() else {};L.ec.update(ext)
@cache
def prime(q):
    if q<2**64 or str(q) in L.ec:return L.certified(q)
    rows=pock[str(q)];F=1;seen=set()
    for p,e,a in rows:
        assert 2<=p<q and prime(p) and p not in seen and e>=1 and pow(a,q-1,q)==1 and gcd(pow(a,(q-1)//p,q)-1,q)==1;seen.add(p);F*=p**e
    assert (q-1)%F==0 and F*F>q;return True

def checkrow(b,axes,js,roots,edges,head,bits):
    r=L.Replay.__new__(L.Replay); rows=r.rows={7:18,L.P:4,**dict(zip(axes,js))};assert len(rows)==len(axes)+2 and all(prime(q) and e>=1 for q,e in rows.items());present=set() if b=='neither' else {int(b)};r.ban=19*{'3':5,'5':3,'neither':15}[b]; odd=r.odd=sum(j%2 for j in rows.values());X=r.X=prod(q**j for q,j in rows.items());sig=prod(L.raw(q,j) for q,j in rows.items());S=r.S=sig>>odd;D=S//gcd(X,S);dead=odd>1 or any(j%2 and not q%4==j%4==1 for q,j in rows.items()) or gcd(X*S,r.ban)>1 or gcd(D,X)>1 or sig>2*X or X*D>B
    if dead:assert not bits and not roots and not edges;return False
    roots=set(roots);owner=dict(edges);assert len(owner)==len(edges) and not roots&owner.keys() and all(D%q==0 or q in present for q in roots);pool=roots|owner.keys();r.kids={z:[] for z in pool}
    for q in pool:assert prime(q) and q not in rows and r.ban%q!=0
    if bits==-1:
        assert not edges; num=sig;den=X
        for q in roots:
            a=max(1,L.val(D,q));ex=a
            while (ex%2 and (odd or not ex%4==q%4==1)) or math.gcd(L.raw(q,ex),r.ban)>1:ex+=1
            num*=L.raw(q,ex);den*=q**ex
        assert num>2*den;return False
    for q,z in edges:assert z in pool and D%q and q not in present;r.kids[z].append(q)
    st=list(roots);seen=set()
    while st:
        q=st.pop();assert q not in seen;seen.add(q);st.extend(r.kids[q])
    assert seen==pool;r.roots=roots;r.lo={q:max(1,L.val(D,q)) for q in roots};r.base=X*D//prod(q**L.val(D,q) for q in roots);r.head=head;r.pool=X*D*prod(owner)*prod(present);r.cell=cache(r._cell)
    bound=r.other([])[1];r.cell.cache_clear();assert bits>0 and min((B+1).bit_length(),bits)==bound.bit_length(),(bits,bound.bit_length());return bound<=B

def pairs(b):
    rec=json.loads((H.parent/'Low/Certificate.json').read_text())['4'][b];return sorted((i,j) for z in rec['complement_groups'] for i in L.expand(z['first']) for j in L.expand(z['second']))
def main():
    assert __debug__ and L.raw(7,18)==419*L.P
    c=J('Certificate.json');live=J('Live.json');assert set(c['rows'])==set(live)=={'3','5','neither'} and 1<=c['head']<=1024
    for b,data in c['rows'].items():
        assert [[i,j] for i,j,*_ in data]==list(map(list,pairs(b)));out=[]
        for i,j,roots,ids,bits in data:
            assert len(set(roots))==len(roots) and all(0<=k<len(c['edges']) for k in ids)
            if checkrow(b,[A,Y],[i,j],roots,[c['edges'][k] for k in ids],c['head'],bits):out.append([i,j,bits])
        assert out==live[b];print('PASS',b,len(out),'/',len(data),flush=True)
if __name__=='__main__':main()
