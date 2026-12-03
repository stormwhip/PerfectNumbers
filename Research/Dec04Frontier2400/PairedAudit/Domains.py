"""Recompute the two fixed-root covers, not the arithmetic of inherited terminal certificates."""
import gzip, hashlib, json
from math import prod,lcm,gcd,isqrt
from pathlib import Path
H=Path(__file__).resolve().parent; D=H.parent; R=D.parent; N=D/'Root1930'; G=D/'LinearWide'
B=10**2400
T=(19**31-1)//18
S={1:48837672001,2:1517447385988826624856071573502814124388188817307601190223067900871037679977,12:130027,18:42409}
def get(p):return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
def vp(n,p):
    v=0
    while n%p==0:v+=1;n//=p
    return v
def state(rows,bans):
    assert len(dict(rows))==len(rows)
    x=prod(p**a for p,a in rows);s=prod((p**(a+1)-1)//(p-1) for p,a in rows);odd=s//(s&-s)
    legal=all(p not in bans and a>0 and (a%2==0 or a%4==p%4==1) and vp(odd,p)<=a for p,a in rows) and sum(a%2 for p,a in rows)<=1 and gcd(odd,prod(bans))==1 and s<=2*x and lcm(odd,x)<=B
    return lcm(odd,x),legal

def split(rows,p,bans=()):
    bare,ok=state(rows,bans);assert ok and p not in dict(rows) and p not in bans
    u=vp(bare,p);assert u>0
    e=u;live=[]
    while bare<=B:
        if state([*rows,(p,e)],bans)[1]:live.append(e)
        e+=1;bare*=p
    assert bare//p<=B<bare
    return live,e

def r19():
    first,t=split([(19,30)],T);d=get(R/'Night2400/Fibers19x30.json.gz');assert d['pivot']==T and set(first)-set(map(int,d['cases']))==set(S) and len(first)==23 and t==62
    second={f:split([(19,30),(T,f)],p) for f,p in S.items()};rem={(f,h) for f,(dom,tail) in second.items() for h in dom};assert len(rem)==214
    take=lambda ss:{tuple(map(int,s.split('_'))) for s in ss}
    flash=get(R/'FlashOvernight2400/Keys1930/Coverage.json');closed=take(flash['closed']);assert closed<=rem;rem-=closed;assert rem==take(flash['open'])
    for f in ('Certificates.json','GrowthCertsV2.json'):
        doc=get(R/'Dec02Frontier2400/NineteenDomains'/f)['30'];cells=take(doc['cells']);assert cells<=rem;rem-=cells;assert rem==take(doc['remaining'])
    new={tuple(map(int,p.stem[1:].split('_'))) for p in (N/'Certificates').glob('*.v22')};assert len(new)==22 and not {(2,8),(2,12)}&new;new.update(((2,8),(2,12)));assert new<=rem;rem-=new;assert len(rem)==118
    dom,tail=split([(19,30),(T,2),(S[2],10)],467187333647);assert dom==list(range(2,33,2)) and tail==68
    return dict(first=first,tail=t,open_second={f:sorted(h for g,h in rem if f==g) for f in S},second_tails={f:xs[1] for f,xs in second.items()},f2h10_baseline=[2])

def r31():
    bans=(19,7,11);p,s=31,3229;first,t=split([(p,268)],s,bans);assert len(first)==76 and t==458
    pack=R/'AstraFinalAfternoon2400/ThirtyOne/Certificate268Union73.json.gz';assert hashlib.sha256(pack.read_bytes()).hexdigest()=='015161d6cedeaa45fa5a566dc7fc690f13c3f683e934b0ad8b579ea93b663a75'
    cases=get(pack)['cases'];assert set(map(int,cases))==set(first) and {int(k) for k,v in cases.items() if v is None}=={102,156,210}
    sigma=(p**269-1)//(p-1);A=sigma//s;C=(s**103-1)//(s-1);X=p**268*s**102;assert vp(sigma,s)==1 and gcd(X,A*C)==gcd(A,C)==1
    L=X*A*C;guard=max(max(A,C)+1,6001,isqrt(3*B//(2*L))+1);assert 2*L*guard**2>3*B
    # Projection without trusting the producer's scope/domain or residual arrays.
    positive={(i,j):p**i*s**j for i in range(1,269) for j in range(1,102)};Q=10**537
    live={ij for ij,m in positive.items() if 2*m-1<Q};used=set();nrows=0
    files=[*(G.glob('Lower550-*.json')),G/'LowerShort550.json',*(G.glob('Projected*.json'))]
    for file in files:
        doc=get(file); rows=doc if isinstance(doc,list) else doc['rows'];q=10**550
        if file.name.startswith('Projected'):
            if isinstance(doc,list):q=Q
            elif 'exponent' in doc:q=doc.get('factor',1)*10**doc['exponent']
            else:q=int(doc.get('q') or doc['Q'])
        assert q>=Q
        for row in rows:
            ij=tuple(row['ij']);m=positive[ij];assert guard<=2*m-1<q and row['kmax']==q//(2*m)
            assert (row['status']=='excluded' if 'status' in row else row['first_open_k'] is None)
            # Some published windows overlap (e.g. fractional vs integer scope); take a union, not a sum.
            used.add(ij);nrows+=1
    live-=used;assert len(live)==22193
    # Exact coordinates as disjoint inclusive runs, not 22k estimated Euler bases.
    def encode(vals):
        runs=[]
        for k in sorted(vals):
            if runs and runs[-1][-1]==k-1:runs[-1][-1]=k
            else:runs.append([k,k])
        return runs
    # Counterexamples: equality is not a strict size exclusion; positive v_31(q+1) need not equal nonlinear sigma return.
    assert lcm(3**2,3)==9 and lcm(3**2,3)!=3**2*3
    assert (6671113+1)%31 and vp((6671113**6-1)//(6671113-1),31)==1
    assert 2*15-1==29 and (29//30)==0 and (30//30)==1
    return dict(first=first,first_tail=t,first_residual=[102],placements=['q | A','q | C','q outside AC'],origin=[0,0],axes=[[1,268,0],[0,1,101]],positive_raw=len(positive),known_packet_windows=nrows,positive_q537=len(live),positive_q537_j_runs={i:encode(j for k,j in live if i==k) for i in range(1,269)},direct_q536_additions_if_accepted=sorted(ij for ij in live if 2*positive[ij]-1>=10**536))

if __name__=='__main__':
    live=json.loads(json.dumps({'19,30':r19(),'31,268':r31()}))
    assert live==get(H/'Domains.json')
    print('PASS initial roots, historical covers, 118 old seconds and 22193 positive grid positions; 536 alone removes 0.')
