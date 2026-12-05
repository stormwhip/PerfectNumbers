"""Scope g2-only: bounded fresh search on the 16 remaining third heights."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from subprocess import run,TimeoutExpired
import sys
from sympy import isprime
from AssistTwo import BASE,C,HERE,R3,R6,GP,TRIAL,Trial,child_domain,derive,grow,inventory,read,store,verify

TARGET=(6,10,16,18,20,21,22,25,26,28,30,32,33,36,37,38)


def setup(h):
    _,ds,_=inventory(); two=read(TRIAL); outer=ds['2']; b,_=derive(outer)
    receipt=read(HERE/'AssistTwoResidualReceipt.json')['cases']['2']; assert tuple(receipt['remaining'])==TARGET
    pivot=receipt['pivot']; kids,tail=child_domain(outer,b,pivot); assert tail==receipt['bare_tail']
    r=kids[str(h)]; bb,_=derive(r,b)
    f=two['nested']['2']['cases'].get(str(h),two['direct']['2'])['forest']
    return r,bb,f


def explore(h,a):
    rows,b,prior=setup(h)
    path=HERE/f'AssistTwoG2H{h}.json'; hints=HERE/f'AssistTwoG2H{h}Hints.json'
    cfg=argparse.Namespace(tag='Unused',donors=False,no_bank=False,resume=False,preserve=True,
        edges=1000,head=64,lookahead=5,witness_bits=2300,prime_bits=1600,bits=1500,limit=6500,witnesses=1400,rounds=110)
    cfg.factor_source=sorted(R3.glob('SevenFactors*.json'))+[R3/'SevenSharedFactors.json',R6/'LowTwoFactors.json',HERE/'AssistTwoFactors.json']
    cfg.factor_source+=list(HERE.glob('AssistTwoG2*Hints.json'))
    t=Trial(cfg); bank=t.factbook.copy(); found=read(hints) if hints.exists() else {}
    if path.exists():
        prev=read(path)
        if prev['strict_hint']:return
        prior=prev['forest']
    if a.ecm:
        from AssistTwo import score
        st=C.State(rows,absent=b[1:]); _,ff,mark=score(st,prior,True)
        jobs=[(*rows[-1],C.sigma(*rows[-1]))]+sorted((v for v in ff.witness(mark) if v[2]>1),key=lambda v:-v[2])[:a.witness_ecm]
        for p,e,c in jobs:
            for q in {2,*bank.get(f'{p},{e}',())}:
                while c%q==0:c//=q
            if c<=1 or isprime(c):continue
            root='/home/storm/opt/p19-tools/usr'
            try:
                cp=run(['wsl','-d','Ubuntu','--','timeout',str(a.ecm),'env',f'LD_LIBRARY_PATH={root}/lib/x86_64-linux-gnu',f'{root}/bin/ecm','-q','-c','180',str(a.b1)],input=f'{c}\n',text=True,capture_output=True,timeout=a.ecm+6)
                new={int(s) for s in cp.stdout.split() if s.isdecimal() and 2<int(s)<c and c%int(s)==0 and isprime(int(s))}
            except TimeoutExpired:new=set()
            rem=c
            for q in new:
                while rem%q==0:rem//=q
            if new and rem>1 and isprime(rem):new.add(rem)
            if new:
                k=f'{p},{e}'; t.factbook[k]=sorted(set(t.factbook.get(k,()))|new)
            print(h,'ecm',c.bit_length(),sorted(new),flush=True)
    rec=grow(t,rows,b,prior,a.seconds);store(path,rec)
    print(h,{k:v for k,v in rec.items() if k!='forest'},flush=True)
    for k,fs in t.factbook.items():
        new=set(fs)-set(bank.get(k,()))
        if new:found[k]=sorted(set(found.get(k,()))|new)
    store(hints,found)


def pack():
    packet=read(HERE/'AssistTwoResidualPacket.json');packet['cases']={'2':packet['cases']['2']}; branch=packet['cases']['2']; added=[]
    for h in TARGET:
        p=HERE/f'AssistTwoG2H{h}.json'
        if p.exists():
            r=read(p)
            if r['strict_hint']:branch['cases'][str(h)]=r['forest'];added.append(h)
    if not added:return
    need={branch['pivot']}
    for n in branch['cases'].values():need.update(n['roots']);need.update(p for p,z in n['owners'])
    need={p for p in need if p>=2**64}
    path=HERE/'AssistTwoG2Packet.json'; books={**packet['ecpp'],**(read(path)['ecpp'] if path.exists() else {})}
    book={k:v for k,v in books.items() if int(k) in need}
    todo=sorted(need-set(map(int,book)));print('ECPP',len(todo),'of',len(need),'new',added,flush=True)
    def cert(z):
        cp=run(['wsl','-d','Ubuntu','--',GP,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({p}));\n' for p in z),capture_output=True,text=True,check=True,timeout=220)
        ls=[json.loads(s) for s in cp.stdout.splitlines() if s.startswith('[')];assert [x[0][0] for x in ls]==z
        return {str(x[0][0]):x for x in ls}
    with ThreadPoolExecutor(max_workers=4) as pool:
        for b in pool.map(cert,[todo[i:i+12] for i in range(0,len(todo),12)]):book.update(b)
    packet['ecpp']=book
    tmp=HERE/'AssistTwoG2Pending.json';store(tmp,packet); receipt=verify(tmp)
    tmp.replace(path);store(HERE/'AssistTwoG2Receipt.json',receipt)
    print(receipt['new_closed'],receipt['cases']['2']['remaining'],receipt['sha256'],flush=True)


if __name__=='__main__':
    sys.set_int_max_str_digits(0)
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('mode',choices=['run','pack'])
    ap.add_argument('--h',nargs='+',type=int,choices=TARGET,default=TARGET)
    ap.add_argument('--seconds',type=int,default=18);ap.add_argument('--ecm',type=int,default=20)
    ap.add_argument('--b1',type=int,default=50000);ap.add_argument('--witness-ecm',type=int,default=0)
    a=ap.parse_args()
    if a.mode=='pack':pack()
    else:
        for h in a.h:explore(h,a)
