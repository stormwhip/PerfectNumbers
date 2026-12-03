"""Trusted Q536 replay, conditional on chronological replay of all pinned predecessors."""
import argparse,hashlib,io,json,subprocess,sys,tempfile
from pathlib import Path
from time import perf_counter
from math import prod
sys.path.insert(0,str(Path(__file__).resolve().parent))
from Stream536Verify import (X,Y,EXTRA,LO,HI,Q,K,PIN,PAIR_CAP,LIST_CAP,C7,F,alphabet,
                             frozen_scope,packet,need,controls)
from Delta538 import jsonable,BOTH_R,R
from Delta539 import pinned_json
from Delta540 import choose
from OwnerProfile148 import execute as prove_mass,hint

CPP_SHA='6a90efdd874326d8bf52448ff93f086d1fa17db637bc54f5d92e71944af51303'
FLAGS=('-std=c++17','-O3','-Wall','-Wextra','-Werror')
STREAM_STATS=(61_689_600,62_866_766,20_332_267,19_974_866)
STDOUT_CAP=512*1024
MAX_EMISSIONS=4096


def pin(data):return hashlib.sha256(data).hexdigest()


def exact_seventh(n):
    need(n>=1,'nonpositive cofactor')
    l=1;h=1<<((n.bit_length()+6)//7)
    while l<=h:
        m=(l+h)//2;p=m**7
        if p==n:return m
        if p<n:l=m+1
        else:h=m-1
    return None


def witness(n):
    cofactor,rem=divmod(F.A,n)
    if rem:return 'not-divisor'
    root=exact_seventh(cofactor)
    need(root is None,('unresolved y and exact seventh-root shape; primality not assumed',n,root))
    return 'not-seventh-power'


def plan():
    parts,gaps=frozen_scope()
    filters=tuple(tuple((p,alphabet(p)) for p in g) for g in (X,Y,EXTRA))
    data=packet(LO,HI,*filters,PAIR_CAP,65536)
    counts=[[len(v) for _,v in g] for g in filters]
    a,b=[prod(p for p,_ in g) for g in filters[:2]]
    nx,ny=[prod(vs) for vs in counts[:2]]
    nodes=[sum(prod(vs[:i]) for i in range(len(vs)+1)) for vs in counts[:2]]
    alphas=list(map(sum,counts));slots=ny+65537+sum(alphas)+4*max(alphas[:2])+1024
    need((nx,*nodes,slots)==STREAM_STATS,'changed production CRT traversal or capacity')
    projected=nx*ny*(HI-LO+1)//(a*b)
    need(projected==80_455_230 and HI-LO+1>=a,'production c7 alignment changed')
    others={}
    for task in gaps:
        if task[0]==C7:continue
        p=choose(task,-1);est=p.get('projected_pairs',0);sizes=p.get('sizes',[])
        need(0<=est<=PAIR_CAP and sum(sizes)<=LIST_CAP and
             (int(p['modulus'])>=task[2] if 'modulus' in p else p.get('excluded') is True and p.get('candidates')==0),
             ('unsafe auxiliary gap',task,p))
        others[task]=(est,sizes)
    need(len(others)==14 and sum(est for est,_ in others.values())==3_120_193,'changed auxiliary work')
    return parts,gaps,others,filters,data,projected


def build(compiler,d):
    src=Path(__file__).resolve().with_name('Stream536.cpp').read_bytes().replace(b'\r\n',b'\n')
    need(pin(src)==CPP_SHA,'changed pinned native source')
    source=d/'Stream536.cpp';source.write_bytes(src)
    exe=d/'Stream536.exe'
    subprocess.run([compiler,*FLAGS,str(source),'-o',str(exe)],check=True)
    return exe


def consume(proc,filters):
    # Input is file-backed and stdout/stderr share a single bounded pipe.
    # Completion after every emitted N is mandatory; disposal on bad input
    # or overflow is fail-closed. No untrusted receipt can bypass this run.
    seen=set();survivors=[];used=0;done=None
    while True:
        raw=proc.stdout.readline(256)
        if not raw:break
        used+=len(raw);need(raw.endswith(b'\n') and used<=STDOUT_CAP and done is None,'native output bound or data after completion')
        row=raw.split();need(row and all(set(s)<=set(b'0123456789') and len(s)<=38 for s in row[1:]),'invalid native output token')
        if row[0]==b'N':
            need(len(row)==2 and len(seen)<MAX_EMISSIONS,'native emissions cap or bad line')
            n=int(row[1]);need(LO<=n<=HI and n not in seen and all(n%p in v for g in filters for p,v in g),'invalid/duplicate native survivor')
            seen.add(n);survivors.append((n,witness(n)))
        elif row[0]==b'COMPLETE':
            need(len(row)==8,'bad completion count');done=tuple(map(int,row[1:]))
        else:raise ValueError(('native error/unexpected output',raw))
    need(proc.wait()==0 and done is not None,'native nonzero status or missing completion')
    primary,secondary,nx,windows,xnodes,ynodes,slots=done
    need(0<=secondary==len(seen)<=primary<=PAIR_CAP and (nx,xnodes,ynodes,slots)==STREAM_STATS and
         nx<=windows<=2*nx,'native tally mismatch')
    return dict(excluded=True,candidates=primary,tested=secondary,visits=nx,windows=windows,xnodes=xnodes,
                ynodes=ynodes,slots=slots,survivors=sorted(survivors))


def c7(exe,data,filters):
    with tempfile.TemporaryFile('w+b') as inp:
        inp.write(data.encode('ascii'));inp.seek(0)
        with subprocess.Popen([str(exe),'--full'],stdin=inp,stdout=subprocess.PIPE,stderr=subprocess.STDOUT) as proc:
            try:return consume(proc,filters)
            except BaseException:
                if proc.poll() is None:proc.kill()
                raise


def execute(exe,checks,expected_mass=None):
    parts,gaps,others,filters,data,projected=checks
    met=prove_mass(K,Q)
    prior=pinned_json('Budget147Q537Delta.json',PIN)
    need(set(prior['mass']['satellites'])<=set(met['satellites']),'prepaid satellite support lost')
    if expected_mass is not None:need(jsonable(met)==expected_mass,'fresh K148 mass mismatch')
    print('mass proof',met['mass'],flush=True)
    results=[];total=0
    for task in gaps:
        key,lo,hi=task
        if key==C7:
            z=c7(exe,data,filters);est=projected
        else:
            est,sizes=others[task];z=choose(task,PAIR_CAP)
            need(z['excluded'] is True and 0<=z['tested']<=z['candidates']<=PAIR_CAP,('unresolved auxiliary gap',task,z))
        total+=z['candidates'];need(total<=PAIR_CAP,'aggregate actual count exceeded')
        print(task,z,flush=True)
        results.append(dict(key=key,power=key[2],interval=(lo,hi),projected=est,result=z))
    return dict(Q=str(Q),K=str(K),K_A=str(K*BOTH_R//R),baseQ537=PIN,source_sha256=CPP_SHA,build_flags=FLAGS,
                input_sha256=pin(data.encode('ascii')),mass=met,cap=PAIR_CAP,slots_cap=LIST_CAP,partition=parts,
                tests=results,total_candidates=total)


def self_test(exe):
    need(hint()==(3500201,4,689261),'changed one-hint K148 scope')
    controls(exe)
    for x in (1,2,17,F.A):need(exact_seventh(x**7)==x,'seventh-root false negative')
    for x in (2,17):need(exact_seventh(x**7-1) is None and exact_seventh(x**7+1) is None,'seventh-root false positive')
    # Exercise the production streaming consumer without invoking native full mode.
    class Mock:
        def __init__(self,data,exitcode=0):self.stdout=io.BytesIO(data);self.exitcode=exitcode
        def wait(self):return self.exitcode
    done=b'COMPLETE 0 0 61689600 61689600 62866766 20332267 19974866\n'
    need(consume(Mock(done),())['candidates']==0,'consumer valid completion')
    # Exercise actual shape/division on an emitted nondivisor.
    n=next(n for n in range(LO,LO+100) if F.A%n)
    line=f'N {n}\n'.encode();once=done.replace(b'0 0 ',b'1 1 ',1)
    need(consume(Mock(line+once),())['survivors']==[(n,'not-divisor')],'consumer failed to verify an emission')
    for src in (Mock(done+done),Mock(done,2),Mock(b''),Mock(done.replace(b'62866766',b'62866765')),
                Mock(done.replace(b'61689600 61689600',b'61689600 0')),Mock(line+line+once),
                Mock(b'N '+b'1'*300+b'\n'+done)):
        try:consume(src,())
        except ValueError:pass
        else:raise ValueError('consumer accepted malformed or inconsistent output')
    print('PASS exact seventh-power shape and bounded receipt controls')


if __name__=='__main__':
    need(__debug__,'frozen helpers require assertions')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--compiler',default='g++')
    mode=p.add_mutually_exclusive_group(required=True);mode.add_argument('--self-test',action='store_true');mode.add_argument('--prove',action='store_true')
    p.add_argument('--compare',type=Path);p.add_argument('--out',type=Path);p.add_argument('--mass-out',type=Path)
    a=p.parse_args();need(not a.self_test or not (a.compare or a.out or a.mass_out),'output options require explicit --prove')
    t=perf_counter();checks=plan()
    print('scope',len(checks[0]),len(checks[1]),checks[-1],flush=True)
    with tempfile.TemporaryDirectory() as work:
        exe=build(a.compiler,Path(work))
        if a.self_test:self_test(exe);raise SystemExit(0)
        old=json.loads(a.compare.read_bytes()) if a.compare else None
        z=jsonable(execute(exe,checks,old['mass'] if old else None))
    if old:need(z==old,'full Q536 receipt mismatch')
    for path,obj in ((a.out,z),(a.mass_out,z['mass'])):
        if path:
            with path.open('x',encoding='ascii') as f:json.dump(obj,f,indent=1);f.write('\n')
    print('COMPLETE',len(z['tests']),z['total_candidates'],perf_counter()-t,flush=True)
