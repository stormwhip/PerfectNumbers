"""Compile and replay only from checked-in source. No executable input; pure Python pow default.
The full run can take hours, especially s=722 without the optional OpenSSL speedup.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
from concurrent.futures import ThreadPoolExecutor
import os,sys,shutil,argparse,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
import TwoLevels as z, DeepPrefix as d
from PositiveBound import ceiling
if not __debug__:raise RuntimeError('Use unoptimized Python')
BASE=Path(__file__).resolve().parent
HIST=BASE.parents[2]/'AstraFinalAfternoon2400'/'Three'

def compile_from(source,out):
    compiler=shutil.which('g++') or shutil.which('clang++')
    if not compiler:raise RuntimeError('g++ or clang++ (GNU __int128 support) is required')
    assert source.is_file() and not out.exists()
    run([compiler,'-O3','-std=c++17',str(source),'-o',str(out)],check=True)
    assert out.is_file()

def go(depths,opens,workers):
    meta=json.loads((BASE/'Result.json').read_text(encoding='utf-8'))
    assert 43<=depths<=meta['closed_depths'] and 1<=workers<=8
    if opens:
        from FastMod import pp
        d.pow=lambda x,e,n:pow(x,e,n) if e.bit_length()<64 else pp(x,e,n)
        for w in [2,3,5,7]:
            n=2*3**722-1;assert d.pow(w,n-1,n)==pow(w,n-1,n)
    with TemporaryDirectory(prefix='opn-verified-deep3-') as tmp:
        bin=Path(tmp)/('range.exe' if os.name=='nt' else 'range')
        compile_from(HIST/'Range.cpp',bin)
        rough={}
        for K,endpoint,probes in meta['roughness_passes']:
            v=run([str(bin),'3','857',str(K)],text=True,check=True,capture_output=True)
            expected=f'PASS 3 857 {K} {endpoint} {probes}'
            assert v.stdout.strip()==expected and endpoint==1+1714*K
            print(expected,flush=True);rough[K]=endpoint+1
        if depths==44:
            pos=Path(tmp)/('positive.exe' if os.name=='nt' else 'positive')
            compile_from(BASE/'SupportRange.cpp',pos)
            expected_rows=meta['positive_supplier_sieve']['counts_by_shard']
            assert len(expected_rows)==8
            def check(i):
                step=6250000000;lo=1+i*step;hi=(i+1)*step
                v=run([str(pos),str(lo),str(hi)],text=True,check=True,capture_output=True).stdout.strip()
                assert v==f'PASS-SUPPLIER {lo} {hi} {1+10284*hi} {expected_rows[i]}'
                print(v,flush=True)
            with ThreadPoolExecutor(max_workers=workers) as pool:list(pool.map(check,range(8)))
        assert z.primitive()==(5915,2526) and z.isqrt(z.A)**2<z.A
        M,O,own,t=z.tree(30000);assert len(own)==653 and t==29
        d.tariff=lambda:M
        def front(R):
            outside=[];inside=[]
            for s in range(680,857):
                y=3**s;k=856-s;q=min(z.lower_euler(y,1),z.lower_euler(y,2));den=max(z.W,q)*(z.W//y+4)
                if z.ext(q,s,R,O):outside.append(s)
                for i in range(k+1):
                    u=z.X*q*M[k-i];rr=R**(2*i)
                    if u*max(z.A*R,rr)<=z.B and 2*u*q*rr<=3*z.B and u*q*y*max(z.A,rr)<=z.B*den:
                        inside.append(s);break
            return outside,inside
        R1=rough[3000000000];R2=rough[10000000000]
        assert front(R1)==(list(range(731,857)),list(range(720,857)))
        U,V=front(R2);assert U==list(range(732,857)) and set(V)<=set(range(720,857))
        for rec in meta['short_windows']:
            s=rec['s']
            if s>=680+depths:continue
            R=R1 if s==720 else R2
            H=d.bound(s,R) if s<=722 else ceiling(s,R,2+10284*50000000000,M)
            assert H==rec['m_max']
            rows=d.scan(s,R,H)
            assert rows=={'no-order':rec['no_order'],'Fermat':rec['fermat_failure'],'subgroups':rec['conditional_subgroup_rows']} and rec['survivors']==0
        assert sorted(r['s']for r in meta['short_windows']if r['s']<680+depths)==list(range(720,680+depths))
        print('FULL CHECK PASSED:',depths,'complete E3 depths, 680..',679+depths,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--depths',type=int,choices=[43,44]);p.add_argument('--openssl',action='store_true');p.add_argument('--workers',type=int,default=1);a=p.parse_args()
    target=json.loads((BASE/'Result.json').read_text(encoding='utf-8'))['closed_depths'] if a.depths is None else a.depths
    go(target,a.openssl,a.workers)
