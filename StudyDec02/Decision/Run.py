"""Prospective, grouped, bounded OR-action experiments. Run with python -I -B."""
import argparse, gzip, json, math, os, statistics, subprocess, sys, time
from pathlib import Path
from functools import lru_cache
H=Path(__file__).resolve().parent
R=H.parents[1]/'Research'
sys.path.insert(0,str(R/'Nov25/Compose'))
import Compose as C
CAP=0.50
HEAD=24
B=C.B
KEYS={(11,4):3221,(13,4):30941,(11,16):50544702849929377,(11,18):6115909044841454629,(11,6):45319,(19,46):70169234660105574400577005075855017842743056666917902427141}
P8=24971188701246393499693;P24=1249563624711317169570468747276672763279080661651
A10=4098026841288271
# Only public membership / partition constants; not post-action labels.
def targets():
    out={}
    def put(stage,p,e,f,*axes):
        rr=[(p,e),(KEYS[p,e],f),*axes];out[':'.join(map(str,[p,e,f,*[a for _,a in axes]]))]=(stage,rr)
    for p,e,fs in [(11,4,[105,108,121,129,137,144,145,149,152,157,158,173]),(13,4,[85,102,128,142,148,185,186,196,226,228,240])]:
        for f in fs:put('train',p,e,f)
    for f in [16,46,24]:put('history',11,16,f)
    for h in [2,4,6,8]:put('blind',19,46,10,(A10,2),(23,h))
    put('blind',19,46,12)
    for f in [1,2]:put('blind',11,18,f)
    for h in [1,4]:put('blind',11,18,8,(P8,h))
    for h in [4,6,22,24,46,60]:put('blind',11,18,30,(3349427,h))
    put('blind',11,6,24,(P24,6));return out

def sieve(n):
    s=bytearray(b'\1')*(n+1);s[:2]=bytes(2)
    for p in range(2,math.isqrt(n)+1):
        if s[p]:s[p*p::p]=bytes((n-p*p)//p+1)
    return [p for p in range(3,n+1,2) if s[p]]
PR=sieve(10000)
def factors(n):
    r=[]
    for p in PR:
        if n%p==0:
            r.append(p)
            while n%p==0:n//=p
        if p*p>n:break
    if n>1 and n<2**64 and C.pc.prime64(n):r.append(n)
    return r

def pool(rows):
    s=C.State(rows);assert not direct(s)
    roots=set(factors(s.D))
    # Independent algebraic splitting of divisor sums via prime-index layers;
    # no factor hints from the answer packet. Include residual proven primes.
    for z,e in rows:
        for d in range(1,e+2):
            if (e+1)%d:continue
            for l in range(2,min(d,257)+1):
                if d%l or not (l==2 or l in PR):continue
                v=(z**d-1)//(z**(d//l)-1);v>>=(v&-v).bit_length()-1
                roots.update(p for p in factors(v) if s.D%p==0)
    rr=sorted(roots,reverse=True);edges={}
    for z in rr:
        for e in [1,2,4]:
            if not s.possible(z,e,C.valuation(s.D,z)):continue
            n=C.sig_odd(z,e)
            for q in factors(n):
                if q not in rr and q not in s.rows and q not in s.bad and s.D%q:edges.setdefault(q,z)
    ed=sorted(edges.items(),key=lambda a:(-a[0].bit_length(),a));acts=[('root',0,rr,[])];
    if ed:acts+=[('graft',0,rr,ed)]
    for p in rr[:3]:acts.append(('split',p,rr,ed))
    return s,acts

def direct(s):return s.conflict or s.base>B or s.S*(2 if s.fixed_euler else 1)>2*s.X

def fbound(s,rr,ed,head):
    C.validate_forest(s,rr,ed,head,C.pc.prime64);return C.Forest(s,rr,ed,head).lower()[0]

def gap(n):return max(0.,math.log2(B)-math.log2(n))

def evaluate(rows,s,act,trial=False):
    kind,p,rr,ed=act; head=3 if trial else HEAD
    if kind!='split':
        n=fbound(s,rr,ed,head);return dict(gap=gap(n),open=int(n<=B),closed=n>B,paid=1,tail=None,done=True,subclosed=0)
    # Deleting the pivot AND its subtree makes the unchanged forest bound
    # independent of the exponent beyond the valuation already in D.
    r0=[z for z in rr if z!=p];e0=[(a,b) for a,b in ed if b!=p];v=C.valuation(s.D,p);aux=fbound(s,r0,e0,head);M,rem=divmod(aux,p**v);assert rem==0
    t=v;u=M*p**t
    while u<=B:u*=p;t+=1
    opts=[e for e in range(v,t) if s.possible(p,e,v)];limit=2 if trial else 16
    g=0.;op=0;closed=0
    for e in opts[:limit]:
        st=C.State(rows+[(p,e)])
        if direct(st):closed+=1;continue
        # Re-derive root compulsion / graph on each child; no target-specific
        # support transferred. Detached children may become compelled roots.
        labels=set(rr)|{a for a,b in ed};roots=sorted(z for z in labels-set(st.rows) if st.D%z==0);es=[(a,b) for a,b in ed if a not in roots and b in roots and a not in st.rows];n=fbound(st,roots,es,head)
        op+=n<=B;closed+=n>B;g=max(g,gap(n))
    rem=len(opts[limit:]);op+=rem
    if rem:g=max(g,gap(M*p**opts[limit]))
    return dict(gap=g,open=op,closed=not op,paid=min(len(opts),limit),tail=t,done=not rem,subclosed=closed)

def feat(s,a):
    k,p,rr,ed=a
    return [1.,float(k=='graft'),float(k=='split'),gap(s.base)/8000,len(rr)/12,len(ed)/20,math.log2(max(1,p))/64,sum(math.log2(z) for z in rr)/300,float(s.fixed_euler)]

def trialfeat(s,a,o,dt):return feat(s,a)+[(gap(s.base)-o['gap'])/1000,math.log1p(o['open'])/5,o['paid']/2,min(dt,1)*10]

def value(s,o,dt):return (gap(s.base)-o['gap'])/8000+2*int(o['closed'])-0.04*math.log1p(o['open'])-dt

def dot(x,y):return sum(a*b for a,b in zip(x,y))

def clear():
    for mod in [C,C.pc]:
        for f in vars(mod).values():
            if hasattr(f,'cache_clear'):f.cache_clear()

def train():
    X=[];Z=[];Y=[];logs=[];start=time.process_time();wall=time.perf_counter()
    for name,(stage,rows) in targets().items():
        if stage!='train':continue
        clear();s,acts=pool(rows)
        for a in acts:
            t=time.process_time();o=evaluate(rows,s,a,True);dt=time.process_time()-t;t=time.process_time();full=evaluate(rows,s,a);cost=time.process_time()-t
            X.append(feat(s,a));Z.append(trialfeat(s,a,o,dt));Y.append(value(s,full,cost));logs.append(dict(id=name,kind=a[0],pivot=a[1],probe=o,probeCPU=dt,full=full,fullCPU=cost,childPrefixCensored=not full['done'],utility=Y[-1]))
    def ridge(x):
        # Tiny regularized normal equations, Gauss-Jordan with pivoting.
        n=len(x[0]);m=[[sum(r[i]*r[j] for r in x)+0.2*(i==j) for j in range(n)]+[sum(r[i]*y for r,y in zip(x,Y))] for i in range(n)]
        for j in range(n):
            k=max(range(j,n),key=lambda i:abs(m[i][j]));m[j],m[k]=m[k],m[j];d=m[j][j];m[j]=[v/d for v in m[j]]
            for i in range(n):
                if i!=j:m[i]=[a-m[i][j]*b for a,b in zip(m[i],m[j])]
        return [r[-1] for r in m]
    w=ridge(X);v=ridge(Z);cut=statistics.median(Y)
    data=dict(w=w,v=v,cut=cut,rows=logs,trainCPU=time.process_time()-start,trainWall=time.perf_counter()-wall)
    (H/'Training.json').write_text(json.dumps(data,indent=1)+'\n');print('training',len(logs),data['trainCPU'])

def verify_receipt(packet):
    rows=targets()[packet['id']][1];s,acts=pool(rows);act=acts[packet['i']];assert packet['action']==[act[0],act[1]]
    o=evaluate(rows,s,act,packet['trial']);assert o['closed'] and o['done'] and o==packet['out'];return True

def run_one(name,rows,policy,model):
    clear();t=time.process_time();wall=time.perf_counter();extra=0.;events=[];s,acts=pool(rows);basegap=gap(s.base);best=basegap;win=None;timed=False;stopped=False
    def cpu():return time.process_time()-t+extra
    rank=list(range(len(acts))); probe={};spent={}
    def perform(i,trial):
        nonlocal win,extra,best,timed
        a=acts[i];start=cpu();o=evaluate(rows,s,a,trial);cost=cpu()-start
        rec=dict(i=i,kind=a[0],pivot=a[1],trial=trial,out=o,actionCPU=cost);events.append(rec)
        if o['closed'] and cpu()<=CAP:
            packet={'id':name,'i':i,'action':[a[0],a[1]],'out':o,'trial':trial};path=H/(name.replace(':','-')+'-'+policy+'.receipt.json');path.write_text(json.dumps(packet))
            q=subprocess.run([sys.executable,'-I','-B',__file__,'verify','--receipt',str(path)],check=True,capture_output=True,text=True);extra+=float(q.stdout);rec['verified']=True
        rec['endCPU']=cpu();rec['censored']=rec['endCPU']>CAP
        if not rec['censored']:
            best=min(best,o['gap']);win=i if o['closed'] else win
        else:timed=True
        return o,cost
    if policy in 'BD':
        for i in rank:
            if cpu()>=CAP or win is not None:break
            probe[i],spent[i]=perform(i,True)
        rank=sorted(probe,key=lambda i:(probe[i]['gap'],probe[i]['open'],spent[i],i))
    if policy=='C':rank.sort(key=lambda i:-dot(model['w'],feat(s,acts[i])))
    for j,i in enumerate(rank):
        if win is not None or cpu()>=CAP:break
        if policy=='D' and j>0 and dot(model['v'],trialfeat(s,acts[i],probe[i],spent[i]))<model['cut']:
            stopped=True;break # return whole unspent budget, do not reorder B's candidates
        perform(i,False)
    return dict(id=name,policy=policy,candidates=len(acts),events=events,baseGap=basegap,bestGap=best,win=win,censored=timed or cpu()>CAP,stopped=stopped,cpu=cpu(),wall=time.perf_counter()-wall)

def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['train','history','blind','verify']);p.add_argument('--receipt',type=Path);a=p.parse_args()
    if not __debug__:raise RuntimeError('assertions required')
    if a.stage=='verify':
        verify_receipt(json.loads(a.receipt.read_bytes()));print(time.process_time());return
    if a.stage=='train':train();return
    m=json.loads((H/'Training.json').read_bytes());log=H/(a.stage+'.jsonl')
    with log.open('w') as f:
        for policy in 'ABCD':
            for name,(stage,rows) in targets().items():
                if stage!=a.stage:continue
                rec=run_one(name,rows,policy,m);f.write(json.dumps(rec)+'\n');f.flush()
            print(a.stage,policy,flush=True)
if __name__=='__main__':main()
