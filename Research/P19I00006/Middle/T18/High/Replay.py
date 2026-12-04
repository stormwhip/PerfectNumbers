"""Cold replay of nested exact satellite leaves under t=18, f=22/30."""
from fractions import Fraction
from functools import cache
from hashlib import sha256
from math import gcd,prod
from pathlib import Path
from runpy import run_path
from concurrent.futures import ThreadPoolExecutor
import argparse,gzip,json,subprocess,sys

HERE=Path(__file__).resolve().parent
R=HERE.parents[3]
sys.path[:0]=[str(HERE.parent),str(R/'Nov25/Compose'),str(R/'P7I00007/H2Next')]
from Replay import B,Q,P,S,base,axis,sigma
import Compose
from BigPrime import certify_ecpp,prime64
from Exhaustive import replay as exhaustive
from types import SimpleNamespace

ROOTS={22:28843,30:1304323637}
MORE22={2:4003,4:1725966669365401,6:23953942037109970033,10:337331670086433680681,
        46:4207861496878286317663009423031,66:659206591451,70:38081987,78:9738373451,
        82:27851198178481,100:160591,106:857}
MORE22_COUNTS={2:80,4:28,6:22,10:20,46:6,66:12,70:18,78:12,82:12,100:13,106:29}

def branches(f,fdata):
    p=ROOTS[f]
    x0,d,s0=fdata[f]
    assert prime64(p) and d%p==0 and d%p**2!=0
    out=[]
    h=1
    while x0*p**h<=B:
        if h%2==0 or h%4==p%4==1:
            x=x0*p**h
            odd=s0*sigma(p,h)//(1+h%2)
            if x*(odd//gcd(odd,x))<=B and all(odd%z**(e+1) for z,e in ((P,18),(Q,18),(S,f),(p,h))):
                out.append(h)
        h+=1
    assert len(out)=={22:65,30:42}[f]
    return out,h


def fourth(f,e,fdata):
    r=MORE22[e] if f==22 else 19841
    v={16:65,18:62,28:46}[e] if f==30 else MORE22_COUNTS[e]
    p=ROOTS[f]
    X,D,T=fdata[f]
    X*=p**e
    T*=sigma(p,e)
    assert T%r==0 and r not in (P,Q,S,p) and e%2==0
    if r<2**64:
        assert prime64(r)
    else:
        chain=json.loads((HERE/'FourthPrimes22.json').read_bytes())[str(r)]
        assert certify_ecpp(r,chain)
    out=[]
    h=1
    while X*r**h<=B:
        if h%2==0 or h%4==r%4==1:
            Y=X*r**h
            raw=T*sigma(r,h)
            assert raw&-raw==1+h%2
            odd=raw//(1+h%2)
            if Y*(odd//gcd(odd,Y))<=B and all(odd%z**(a+1) for z,a in ((P,18),(Q,18),(S,f),(p,e),(r,h))):
                out.append(h)
        h+=1
    assert len(out)==v
    return out,h,r


FIFTH={(30,16,2):(30283471,tuple(range(2,49,2))),
       (22,46,6):(276079,tuple(range(2,39,2))),
       (22,66,6):(46633,tuple(k for k in range(1,50) if k%4!=3)),
       (22,4,1):(27075685837,tuple(range(2,55,2))),
       (22,4,22):(7551599034994919,tuple(range(2,15,2))),
       (22,4,6):(4233228735909515725373968186625238925852060320735703157660978942801467283909,(1,2,4,5,6)),
       (22,4,10):(263733434871348614012952300546120050092690132561264795208429219666133324230359065293871825882986606504622037,(1,2,4))}


def fifth(f,e,h,fdata):
    p,r=ROOTS[f],19841 if f==30 else MORE22[e]
    z,expect=FIFTH[f,e,h]
    X,_,T=fdata[f]
    X*=p**e*r**h
    T*=sigma(p,e)*sigma(r,h)
    assert T&-T==1+h%2
    T//=1+h%2
    assert T%z==0 and z not in (P,Q,S,p,r)
    if z<2**64:
        assert prime64(z)
    else:
        chain=json.loads((HERE/'FifthPrimes22.json').read_bytes())[str(z)]
        assert certify_ecpp(z,chain)
    out=[]
    k=1
    while X*z**k<=B:
        if k%2==0 or (not h%2 and k%4==z%4==1):
            Y=X*z**k
            raw=T*sigma(z,k)
            assert raw&-raw==1+k%2
            odd=raw//(1+k%2)
            if Y*(odd//gcd(odd,Y))<=B and all(odd%q**(a+1) for q,a in ((P,18),(Q,18),(S,f),(p,e),(r,h),(z,k))):
                out.append(k)
        k+=1
    assert tuple(out)==expect
    return out,k,z


def verify(f,e,h=None,k=None):
    p=ROOTS[f]
    name=f'F{f}E{e}'+(f'H{h}' if h is not None else '')+(f'K{k}' if k is not None else '')
    raw=(HERE/(name+'.json.gz')).read_bytes()
    data=json.loads(gzip.decompress(raw))
    assert set(data) in ({'ec','pock','roots','edges','head','bad'},{'abundance','ec','pock'})
    assert not set(data['ec'])&set(data['pock'])
    @cache
    def prime(z):
        if z<2**64:return prime64(z)
        k=str(z)
        if k in data['ec']:return certify_ecpp(z,data['ec'][k])
        F=1; seen=set()
        for r,h,a in data['pock'][k]:
            assert r not in seen and 1<r<z and 1<=h<=z.bit_length() and 1<a<z
            assert prime(r) and pow(a,z-1,z)==1 and gcd(pow(a,(z-1)//r,z)-1,z)==1
            seen.add(r);F*=r**h
        return (z-1)%F==0 and F*F>z
    prefix=[(P,18),(Q,18),(S,f),(p,e)]
    assert e%2==0 or e%4==p%4==1
    leaf={}
    if h is not None:
        r=MORE22[e] if f==22 else 19841
        assert e%2==0 and (h%2==0 or h%4==r%4==1)
        prefix.append((r,h))
        leaf[f'exact_{r}_exponent']=h
    if k is not None:
        z,_=FIFTH[f,e,h]
        assert k%2==0 or (not h%2 and k%4==z%4==1)
        prefix.append((z,k))
        leaf[f'exact_{z}_exponent']=k
    if 'abundance' in data:
        roots=data['abundance']; s=Compose.State(prefix)
        assert len(roots)==len(set(roots)) and set(roots).isdisjoint({2,*dict(prefix)})
        assert all(prime(z) and s.D%z==0 for z in roots)
        value=Fraction(s.S*(2 if s.fixed_euler else 1),s.X)
        for z in roots:
            a=Compose.valuation(s.D,z)
            k=a+a%2
            if not s.fixed_euler and z%4==1:k=min(k,a+(1-a)%4)
            value*=Fraction(sigma(z,k),z**k)
        assert value>2
        print(json.dumps({'t':18,'f':f,'satellite_prime':p,'exact_satellite_exponent':e,'PROVED':True,
                          'method':'exact abundance','roots':len(roots),'sha256':sha256(raw).hexdigest(),
                          **leaf}),flush=True)
        return
    roots,edges,head,bad=[data[k] for k in ('roots','edges','head','bad')]
    assert set(bad).isdisjoint({2,*dict(prefix),*roots}) and len(bad)==len(set(bad))
    s=Compose.State(prefix,absent=bad)
    assert not s.conflict and s.bad==tuple(bad) and s.fixed_euler==bool((e+(h or 0)+(k or 0))%2)
    def mn(z,v):return min(v+v%2,v+(1-v)%4) if not s.fixed_euler and z%4==1 else v+v%2
    def A(z,v):return Fraction(sigma(z,v),z**v)
    abundance=prod(A(z,h) for z,h in prefix)*prod(A(z,mn(z,Compose.valuation(s.D,z))) for z in roots)
    assert all(prime(z) and abundance*A(z,mn(z,1))>2 for z in bad)
    Compose.validate_forest(s,roots,edges,head,prime)
    one,_=Compose.Forest(s,roots,edges,head).lower()
    if s.fixed_euler:
        from runpy import run_path
        two=run_path(str(HERE.parents[2]/'Small/Replay.py'))['independent_forest'](s,roots,edges)
    else:
        two=exhaustive(SimpleNamespace(rows=s.rows,X=s.X,D=s.D,bad=s.bad),roots,edges)
    assert one>B and two>B, ('Compose floor bits',one.bit_length(),'independent floor bits',two.bit_length())
    print(json.dumps({'t':18,'f':f,'satellite_prime':p,'exact_satellite_exponent':e,'PROVED':True,
                      'forest_edges':len(edges),'compose_bits':one.bit_length(),
                      'sha256':sha256(raw).hexdigest(),'independent_gt_B':True,
                      **leaf}),flush=True)


def parallel_e(f,domain,workers):
    def run(e):
        cmd=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(HERE/'Replay.py'),
             '--f',str(f),'--e',str(e),'--child-summary']
        proc=subprocess.run(cmd,check=True,capture_output=True,text=True,encoding='utf-8')
        lines=proc.stdout.splitlines()
        assert lines
        result=json.loads(lines[-1])
        assert set(result)=={'t','f','exact_satellite_exponent','whole_e'}
        assert (result['t'],result['f'],result['exact_satellite_exponent'])==(18,f,e)
        assert type(result['whole_e']) is bool
        return proc.stdout,result['whole_e']
    with ThreadPoolExecutor(max_workers=workers) as pool:
        closed=[]
        for e,(text,proved) in zip(domain,pool.map(run,domain),strict=True):
            print(text,end='',flush=True)
            if proved:closed.append(e)
        return closed


def main():
    assert __debug__
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--f',type=int,choices=ROOTS)
    parser.add_argument('--e',type=int)
    parser.add_argument('--h',type=int)
    parser.add_argument('--k',type=int)
    parser.add_argument('--workers',type=int,default=1,help='number of independent exact-e subprocesses')
    parser.add_argument('--child-summary',action='store_true',help=argparse.SUPPRESS)
    args=parser.parse_args()
    assert 1<=args.workers<=64 and (args.workers==1 or args.e is None)
    assert not args.child_summary or (args.e is not None and args.h is None and args.k is None)
    assert args.e is None or args.f is not None
    assert args.h is None or (args.f==30 and args.e in (16,18,28)) or (args.f==22 and args.e in MORE22)
    assert args.k is None or (args.f,args.e,args.h) in FIFTH
    fdata=axis(*base())
    for f in ROOTS:
        if args.f not in (None,f):continue
        out,tail=branches(f,fdata)
        if args.workers>1:
            closed=parallel_e(f,out,args.workers)
            opened=sorted(set(out)-set(closed))
            print(json.dumps({'t':18,'f':f,'first_naked_tail':tail,'closed':closed,'open':opened,'PROVED':not opened}),flush=True)
            continue
        closed=[]
        for e in out:
            if args.e not in (None,e):continue
            if args.h is None and (HERE/f'F{f}E{e}.json.gz').exists():
                verify(f,e);closed.append(e)
            elif (f==30 and e in (16,18,28)) or (f==22 and e in MORE22):
                sub,subtail,r=fourth(f,e,fdata)
                done=[]
                for h in sub:
                    if args.h not in (None,h):continue
                    if args.k is None and (HERE/f'F{f}E{e}H{h}.json.gz').exists():
                        verify(f,e,h);done.append(h)
                    elif (f,e,h) in FIFTH:
                        deeper,deep_tail,z=fifth(f,e,h,fdata)
                        passed=[]
                        for k in deeper:
                            if args.k not in (None,k):continue
                            if (HERE/f'F{f}E{e}H{h}K{k}.json.gz').exists():
                                verify(f,e,h,k);passed.append(k)
                            elif (f,e,h)==(22,4,1) and k in (16,28):
                                donor=HERE.parent/'High401'
                                if (donor/f'K{k}Parent.json.gz').is_file():
                                    sub_k=run_path(str(donor/'Replay.py'))['verify'](k)
                                    assert tuple(sub_k[q] for q in ('t','f','e','h','k','prime'))==(18,22,4,1,k,401)
                                    print(json.dumps(sub_k),flush=True)
                                    if sub_k['status']=='PROVED' and sub_k['whole_k'] is True and sub_k['remaining']==[]:
                                        passed.append(k)
                        if args.k is not None:
                            assert passed==[args.k]
                            return
                        live=sorted(set(deeper)-set(passed))
                        print(json.dumps({'t':18,'f':f,'exact_satellite_exponent':e,f'exact_{r}_exponent':h,
                                          'fifth_prime':z,'first_naked_tail':deep_tail,
                                          'closed':passed,'open':live,'PROVED':not live}),flush=True)
                        if not live:done.append(h)
                    elif (f,e,h)==(22,4,2):
                        donor=HERE.parent/'HighBackup/ReplayHighBackup.py'
                        if donor.is_file():
                            out2=run_path(str(donor))['replay']()
                            assert (out2['f'],out2['e'],out2['h'],out2['pivot'],out2['strict_raw_tail'])==(22,4,2,76544487960776461,66)
                            assert out2['live']==[1,2,4,5,6,8,9,10,12,13,14,16,17,18,20,21,22,24,25,26,28,29,30,32]
                            assert out2['open']==sorted(set(out2['live'])-set(out2['closed']))
                            print(json.dumps(out2),flush=True)
                            if out2['complete_h2']:
                                assert out2['closed']==out2['live'] and not out2['open']
                                done.append(h)
                if args.h is not None:
                    assert args.h in sub and (done==[args.h] or (f,e,args.h) in FIFTH or (f,e,args.h)==(22,4,2))
                    return
                op=sorted(set(sub)-set(done))
                print(json.dumps({'t':18,'f':f,'exact_satellite_exponent':e,'fourth_prime':r,
                                  'first_naked_tail':subtail,'closed':done,'open':op,'PROVED':not op}),flush=True)
                if not op:closed.append(e)
        if args.e is not None:
            assert args.e in out and (closed==[args.e] or (f==30 and args.e in (16,18,28)) or (f==22 and args.e in MORE22))
            if args.child_summary:
                print(json.dumps({'t':18,'f':f,'exact_satellite_exponent':args.e,'whole_e':closed==[args.e]}),flush=True)
        else:
            opened=sorted(set(out)-set(closed))
            print(json.dumps({'t':18,'f':f,'first_naked_tail':tail,'closed':closed,'open':opened,'PROVED':not opened}),flush=True)

if __name__=='__main__':main()
