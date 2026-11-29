"""Independent end-to-end root-276 candidate gate; default rejects any open exact leaf.
--partial: report all exact gaps and verify the current positive trees only. --scope-only: no leaf arithmetic.
--first f: restrict new leaf arithmetic only (cannot print a full verdict). --history reruns all non-new historic gates.
"""
from pathlib import Path
from fractions import Fraction
from hashlib import sha256
from math import gcd,prod
from functools import cache
import argparse,gzip,json,sys,subprocess
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from ForestAudit import primes,prime,lower,sigma,val
RE=H.parents[1]; ROOT=RE.parent;BASE=RE/'FinalNight2400/Ten276';AST=RE/'AstraFinalAfternoon2400';HY=H.parent/'Hybrid';B=10**2400;P0=((19,276),);T=1176672733;Q=90938047640154004421283567941471211810894981635972737129272047925640491256883059096525979990283681579529;U=244980869729503357305949
assert __debug__
read=lambda b: json.loads(gzip.decompress(b))
@cache
def state(P):
    assert len(dict(P))==len(P)
    X=prod(p**h for p,h in P);A=prod(sigma(p,h) for p,h in P);n=A//(A&-A);D=n//gcd(n,X)
    ok=all(h>0 and (not h%2 or h%4==p%4==1) for p,h in P) and sum(h%2 for p,h in P)<=1 and gcd(X,D)==1 and X*D<=B and A<=2*X
    return X,A,D,ok

def domain(P,q):
    X,A,D,ok=state(P);assert ok and q not in dict(P) and D%q==0 and prime(q)
    e=val(D,q);price=X*D; valid=set()
    while price<=B:
        if state(P+((q,e),))[-1]:valid.add(e)
        e+=1;price*=q
    assert price>B and price//q<=B;return valid,e

def abundance(P,roots,b=None):
    X,A,D,ok=state(P);assert ok;support={q:val(D,q) for q in roots};assert len(support)==len(roots) and all(support.values()) and all(prime(q) for q in support) and not set(support)&dict(P).keys()
    if b is not None:assert prime(b) and b not in support and b not in dict(P);support[b]=1
    prodI=Fraction(A,X); # enumerate no Euler here (including elsewhere) or exactly one candidate among the named roots
    choices=[None]+([] if any(h%2 for q,h in P) else [q for q in support if q%4==1])
    for q in choices:
        I=prodI
        for t,k in support.items():
            e=k+( (1-k)%4 if t==q else k%2);I*=Fraction(sigma(t,e),t**e)
        if I<=2:return False
    return True

def history():
    for cmd in ([str(BASE/'Final276.py'),'64'],[str(H/'GeminiBlobs.py')],[str(AST/'Verify.py'),'first19x276x1','first19x276x18','root19-first16-Q1','root19-even-forest','root19-U-position','root19-U-high-ordinary']):
        subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',*cmd],check=True,cwd=ROOT)

def run(packet,partial=False,scope=False,first=None,receipt=None,prior=None):
    raw=packet.read_bytes();data=read(raw);digest=sha256(raw).hexdigest();assert data['key']==[19,276];primes.update(data['ecpp']);trees={tuple(map(tuple,v['rows'])):v for v in data['trees']};assert len(trees)==len(data['trees'])
    frozen=(BASE/'Cases64.json.gz').read_bytes();assert sha256(frozen).hexdigest()=='d6c3e97838d42244f97ee4bc074719dde5bf53bba5b5718ef05ee6dd2bcf73db';old={int(v) for v in read(frozen)};assert len(old)==64
    direct,cap=domain(P0,T);assert (len(direct),cap)==(70,188) and old<=direct and direct-old=={1,2,8,16,18,28}
    archived={P0:{*old,1,18},P0+((T,16),):{1,5,6},P0+((T,28),):set(range(14,28,2))|{1,5,9,13,17,21,25}}
    # Do not assume the search's split list is complete. Discover a pivot only when all descendant records
    # agree; at every internal prefix force prime, valuation, exhaustive range, finite complement, strict tail.
    pivots={P0:T,P0+((T,16),):Q,P0+((T,28),):U}; marked=set();missing=[];bounds=[];coverage=[]
    for rs in trees:
        assert rs[:2] in [P0+((T,e),) for e in (2,8,16,28)]
        for i in range(1,len(rs)):
            P=rs[:i];p=rs[i][0];assert pivots.setdefault(P,p)==p and P not in trees
    def walk(P):
        if P in trees:marked.add(P);return
        if P not in pivots:missing.append(P);return
        q=pivots[P];ls,tail=domain(P,q); skip=archived.get(P,set());assert skip<=ls
        if P==P0+((T,16),):assert ls=={1,2,4,5,6} and tail==15
        if P==P0+((T,28),):assert ls==set(range(2,28,2))|{1,5,9,13,17,21,25}
        coverage.append(([h for p,h in P],q,len(ls),tail,sorted(skip)))
        for e in sorted(ls-skip):walk(P+((q,e),))
    walk(P0);assert marked==set(trees)
    print('packet',digest,'positive leaves',len(marked),'open',len(missing),'exact missing',[[[q,h] for q,h in P] for P in missing],flush=True)
    for key,p,n,tail,skip in coverage:print('SPLIT',key,'prime',p,'length',n,'strict tail',tail,'history',skip)
    # Reuse only locally produced prior receipts bound by caller's expected SHA. Full default NEVER trusts a receipt.
    calc=sha256(Path(__file__).read_bytes()+(H/'ForestAudit.py').read_bytes()).hexdigest();verified=set();cached=set();mode='partial-with-prior-replay' if prior else 'cold'
    if prior:
        rf,sha=prior; content=Path(rf).read_bytes();assert sha256(content).hexdigest()==sha;z=json.loads(content);assert z['calculator']==calc;cached=set(z['verified'])
    if not scope:
        for n,P in enumerate(sorted(marked),1):
            if first is not None and P[1][1]!=first:continue
            tr=trees[P];sig=sha256(json.dumps(tr,separators=(',',':'),sort_keys=True).encode()).hexdigest()
            if sig in cached:verified.add(sig);continue
            r=tr['roots']; assert all(prime(q) for q,h in P)
            if tr.get('abundant'):
                assert abundance(P,r);verified.add(sig);print('ABUNDANT',P,flush=True);continue
            bad=tr.get('bad',[]);assert len(set(bad))==len(bad) and all(abundance(P,r,z) for z in bad)
            forced={b for b in bad if state(P)[1]%b==0}
            if forced:
                # The unmasked fixed sigma compels b, independently forbidden by exact abundance.
                assert forced=={5} and all(state(P)[0]%b for b in forced);verified.add(sig);print('FORCED-BUT-BANNED',P,sorted(forced),flush=True);continue
            own=dict(tr['owners']);assert len(set(r))==len(r) and len(own)==len(tr['owners'])
            assert lower(P,r,own,tr['head'],f'276 leaf {n} {[h for p,h in P]}',bad)
            verified.add(sig)
    if receipt:Path(receipt).write_text(json.dumps(dict(calculator=calc,packet=digest,mode=mode,verified=sorted(verified)),indent=1)+'\n')
    if not partial:assert not missing,('open exact assignments',missing)
    if not (missing or partial or scope or first):print('PASS arithmetic of all new leaves+exact complements, requires inherited history.')
    return missing
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--packet',type=Path,default=HY/'Tree276.json.gz');ap.add_argument('--partial',action='store_true');ap.add_argument('--scope-only',action='store_true');ap.add_argument('--history',action='store_true');ap.add_argument('--first',type=int);ap.add_argument('--receipt',type=Path);ap.add_argument('--prior',nargs=2,metavar=('RECEIPT','SHA256'));args=ap.parse_args()
    if args.history:history()
    run(args.packet,args.partial,args.scope_only,args.first,args.receipt,args.prior)
