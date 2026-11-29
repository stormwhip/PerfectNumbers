"""Re-enumerate 19,222 exact sibling partitions, strip ONLY all-exact ledger exclusions."""
from math import prod,gcd
from pathlib import Path
import gzip,json
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[2];S=ROOT/'AstraFinalAfternoon2400';O=ROOT/'FinalNight2400/Root222';T=7579985624053;R=3705121363;U=3789992812027;V=108501737266216818637411;B=10**2400
assert __debug__
read=lambda p:json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
fs,ss,ts=[read(O/(n+'.json.gz'))['cases'] for n in ('FirstForests','TwoForests','ThirdForests')]
def state(P):
    X=prod(p**h for p,h in P);Y=prod((p**(h+1)-1)//(p-1) for p,h in P);G=Y//gcd(Y,2);D=G//gcd(X,G)
    ok=all(not h%2 or h%4==p%4==1 for p,h in P) and sum(h%2 for p,h in P)<=1 and gcd(D,X)==1 and Y<=2*X and X*D<=B
    return ok,X,D

def domain(P,p):
    ok,X,D=state(P);assert ok and D%p==0;f=0
    while not D%p:D//=p;f+=1
    Z=X*D*p**f;out=set()
    while Z<=B:
        if state(P+[(p,f)])[0]:out.add(f)
        Z*=p;f+=1
    return out,f

A=read(S/'Results.json')['Entries'];rows=[a for a in A if a['Key']==[19,222] and set(a['Conditions'])=={'Exact'}];assert len(rows)==23
registered={tuple(map(tuple,a['Conditions']['Exact'])) for a in rows}
# The Astro ledger alone does NOT cover (1,58): the separate Gemini overlay is required.
gem=read(ROOT/'GeminiFrontier/November28/Certificates.json')['Proofs']; gp={tuple((int(p),int(e)) for p,e in row['ExactPrefix'][1:]) for row in gem if row['Key']==[19,222] and row['Method']=='rational_joint_pricing_fixed_euler'}
assert gp=={((T,1),(R,58)),((T,1),(R,16),(U,42)),((T,1),(R,16),(U,40))};registered|=gp
P=[(19,222)];fd,ft=domain(P,T);assert(len(fd),ft)==(53,144)
assert fd-set(map(int,fs))=={1,2,12,16,18,22,28,40,46}
assert fd-set(map(int,fs))-{40,46,12,16,22,28}=={1,2,18} # seven independently replayed frozen packets prove the six
left=[]
for f in (1,2,18):
    if ((T,f),) in registered: assert f==2;continue
    sd,st=domain(P+[(T,f)],R);assert (len(sd),st)=={1:(47,192),18:(36,146)}[f]
    for g in sorted(sd-set(map(int,ss[str(f)]))):
        key=((T,f),(R,g));tag=f'{f}:{g}';c=ts.get(tag)
        if key in registered or isinstance(c,list):continue
        # A missing third packet row means the entire pair remains, unless closed in ledger above.
        assert c is not None,('uncovered whole second',key)
        if not c['left']:continue
        p=c['q'];td,tt=domain(P+list(key),p);assert td-set(map(int,c['children']))==set(c['left']);surv=sorted(h for h in c['left'] if key+((p,h),) not in registered)
        if surv:print('exact remainder',f,g,p,surv,flush=True)
        for h in surv:left.append((f,g,p,h))
assert left==[(1,22,U,2),(1,22,U,16),(18,2,V,10),(18,22,V,6),(18,22,V,10)]
# Pure projection, conditional on this key's acceptance; do not write a new ledger.
d=read(S/'OpenFrontier.json');z=d['ShardRemainders']; touched=[k for k,v in z.items() if [19,222] in v];after={k:[pair for pair in v if pair!=[19,222]] for k,v in z.items()};after={k:v for k,v in after.items() if v};count=(3072-len(after),len(after),len({tuple(q) for v in after.values() for q in v}),sum(len(v)==1 for v in after.values()));assert touched==['P19_I00046'] and count==(3032,40,49,32);print('Hypothetical independent projection',touched,count)
