"""Fourth-prefix discovery for the four certified remaining (f2,g12) heights."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from subprocess import run,TimeoutExpired
import sys
from sympy import isprime
from AssistTwo import B,BASE,C,HERE,R3,R6,TRIAL,GP,Trial,child_domain,derive,grow,inventory,read,score,select,store,verify

TARGET=('1','2','4','6')


def setup(h):
    _,ds,_=inventory(); stage=read(TRIAL)['nested']['12']; parent=ds['12']
    kids,_=child_domain(parent,BASE,stage['pivot']); rows=kids[h]; bad,_=derive(rows)
    assert h in TARGET
    return rows,bad,stage['cases'][h]['forest']


def runsearch(a):
    h=a.h; rows,bad,original=setup(h)
    st=C.State(rows,absent=bad[1:]); root='/home/storm/opt/p19-tools/usr'
    path=HERE/f'AssistTwoG12H{h}.json'; hints=HERE/f'AssistTwoG12H{h}{a.mode}Hints.json'
    prev=read(path) if path.exists() else {}; prior=prev.get('direct',{}).get('forest',original)
    cfg=argparse.Namespace(tag='Unused',donors=False,no_bank=False,resume=False,preserve=True,
        edges=1050,head=64,lookahead=5,witness_bits=2400,prime_bits=1500,bits=1200,limit=5500,witnesses=1400,rounds=130)
    cfg.factor_source=sorted(R3.glob('SevenFactors*.json'))+[R3/'SevenSharedFactors.json',R6/'LowTwoFactors.json',HERE/'AssistTwoFactors.json']
    cfg.factor_source+=list(HERE.glob('AssistTwoG12*Hints.json'))+list(HERE.glob('AssistTwoDeepG12*Hints.json'))
    trial=Trial(cfg); old=trial.factbook.copy(); found=read(hints) if hints.exists() else {}
    if a.mode=='ecm':
        _,ff,mark=score(st,prior,True)
        jobs={}
        for p,e,c in [(p,e,C.sigma(p,e)) for p,e in rows]+sorted((w for w in ff.witness(mark) if w[2]>1),key=lambda w:-w[2])[:a.count]:
            for q in set(old.get(f'{p},{e}',()))|{2}:
                while c%q==0:c//=q
            if c>1 and not isprime(c): jobs[p,e,c]=None
        def probe(rec):
            p,e,c=rec
            try:
                proc=run(['wsl','-d','Ubuntu','--','timeout',str(a.seconds),'env',f'LD_LIBRARY_PATH={root}/lib/x86_64-linux-gnu',f'{root}/bin/ecm','-q','-c','160',str(a.b1)],input=f'{c}\n',capture_output=True,text=True,timeout=a.seconds+6)
                factors={int(s) for s in proc.stdout.split() if s.isdecimal() and 2<int(s)<c and c%int(s)==0 and isprime(int(s))}
            except TimeoutExpired:factors=set()
            rem=c
            for q in factors:
                while rem%q==0:rem//=q
            if factors and rem>1 and isprime(rem):factors.add(rem)
            print(h,p,e,c.bit_length(),sorted(factors),flush=True)
            return f'{p},{e}',factors
        with ThreadPoolExecutor(max_workers=3) as pool:
            for k,fs in pool.map(probe,jobs):
                if fs: found[k]=sorted(set(found.get(k,()))|fs); store(hints,found)
        return
    if a.mode=='direct':
        rec=grow(trial,rows,bad,prior,a.seconds);prev['direct']=rec
        print(h,{k:v for k,v in rec.items() if k!='forest'},flush=True)
    else:
        # Retain the old selected axis when resuming; otherwise pick smallest exact domain.
        merged=HERE/f'AssistTwoDeepG12H{h}.json'
        if 'fourth' not in prev and merged.exists(): prev.update(read(merged))
        if a.pivot:
            q=a.pivot
            assert isprime(q) and st.D%q==0
            kids,tail=child_domain(rows,bad,q)
            if prev.get('fourth',{}).get('pivot')!=q:prev['fourth']={'pivot':q,'cases':{}}
        elif 'fourth' in prev:
            q=prev['fourth']['pivot']; kids,tail=child_domain(rows,bad,q)
        else:
            rt,_=trial.seed(rows,st,prior,True)
            _,qq,kids,tail=select(trial,rows,bad,rt,8)[0];q=-qq
            prev['fourth']={'pivot':q,'cases':{}}
        print(h,'pivot',q,'domain',list(kids),'tail',tail,flush=True)
        cases=prev['fourth']['cases']; todo=[]
        for j,rr in kids.items():
            bb,loc=derive(rr,bad)
            if loc['reason'] or cases.get(j,{}).get('strict_hint'):continue
            ss=C.State(rr,absent=bb[1:]); rt,ed=trial.seed(rr,ss,prior,True)
            seed={'roots':rt,'owners':ed,'head':64} if j not in cases else cases[j]['forest']
            if j in cases or a.only and int(j) not in a.only:
                if not a.only or int(j) not in a.only:continue
            v=score(ss,seed)[0];todo.append((v,j,rr,bb,seed))
        for v,j,rr,bb,seed in sorted(todo,key=lambda r:(r[0]<=B,int(r[1]) not in (2,4),-r[0],int(r[1])))[:a.count]:
            rec=grow(trial,rr,bb,seed,0 if v>B else a.seconds);cases[j]=rec
            print(h,j,{k:x for k,x in rec.items() if k!='forest'},flush=True)
            store(path,prev)
    store(path,prev)
    for k,fs in trial.factbook.items():
        new=set(fs)-set(old.get(k,()))
        if new:found[k]=sorted(set(found.get(k,()))|new)
    store(hints,found)


def pack(a):
    packet=read(HERE/'AssistTwoResidualPacket.json'); packet['cases']={'12':packet['cases']['12']}
    branch=packet['cases']['12']['cases']; needed=set()
    for h in TARGET:
        p=HERE/f'AssistTwoG12H{h}.json'; fallback=HERE/f'AssistTwoDeepG12H{h}.json'
        if not p.exists() and not fallback.exists():continue
        x={**(read(fallback) if fallback.exists() else {}),**(read(p) if p.exists() else {})}
        if x.get('direct',{}).get('strict_hint'):branch[h]=x['direct']['forest'];continue
        if 'fourth' in x:
            leaves={j:r['forest'] for j,r in x['fourth']['cases'].items() if r['strict_hint']}
            if leaves:branch[h]={'pivot':x['fourth']['pivot'],'cases':leaves}
    def scan(node):
        if 'pivot' in node:
            needed.add(node['pivot'])
            for c in node['cases'].values():scan(c)
        else:needed.update(node['roots']);needed.update(p for p,z in node['owners'])
    scan(packet['cases']['12']);needed={p for p in needed if p>=2**64}
    book={k:v for k,v in packet['ecpp'].items() if int(k) in needed}
    for path in HERE.glob('AssistTwoG12*Packet.json'):
        book.update({k:v for k,v in read(path)['ecpp'].items() if int(k) in needed})
    todo=sorted(needed-set(map(int,book))); print('ECPP needed',len(todo),'of',len(needed),flush=True)
    def cert(ls):
        cp=run(['wsl','-d','Ubuntu','--',GP,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({p}));\n' for p in ls),text=True,capture_output=True,check=True,timeout=220)
        chains=[json.loads(x) for x in cp.stdout.splitlines() if x.startswith('[')]
        assert [r[0][0] for r in chains]==ls
        return {str(r[0][0]):r for r in chains}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for fs in pool.map(cert,[todo[i:i+12] for i in range(0,len(todo),12)]):book.update(fs)
    packet['ecpp']=book
    tag='Full' if a.full else ''
    pending=HERE/f'AssistTwoG12{tag}Pending.json';store(pending,packet)
    receipt=verify(pending); print(receipt['new_closed'],receipt['cases']['12']['remaining'],receipt['sha256'],flush=True)
    if a.full: assert receipt['new_closed']==[12]
    pending.replace(HERE/f'AssistTwoG12{tag}Packet.json');store(HERE/f'AssistTwoG12{tag}Receipt.json',receipt)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode',choices=['pack','direct','ecm','fourth']);ap.add_argument('h',nargs='?',choices=TARGET)
    ap.add_argument('--seconds',type=int,default=12);ap.add_argument('--count',type=int,default=15)
    ap.add_argument('--only',type=int,nargs='+');ap.add_argument('--b1',type=int,default=60000)
    ap.add_argument('--pivot',type=int);ap.add_argument('--full',action='store_true')
    a=ap.parse_args()
    if a.mode=='pack':pack(a)
    elif a.h:runsearch(a)
    else:ap.error('height required')
