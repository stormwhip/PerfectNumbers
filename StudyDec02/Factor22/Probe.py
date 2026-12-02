"""C141 low-resource factor probe (Linux, stdlib + GMP-ECM). CPU capped per lane."""
import argparse,json,os,re,resource,shutil,subprocess,time
from pathlib import Path
H=Path(__file__).resolve().parent
P=3349427
N,r=divmod(P**23-1,(P-1)*461);assert r==0 and len(str(N))==141
assert pow(P,23,N)==1 and pow(P**6,4,N)==P

def run(tag,opts,limit,ecm,env):
    f=H/(tag+'.log');w=time.monotonic();c=resource.getrusage(resource.RUSAGE_CHILDREN)
    def cap():resource.setrlimit(resource.RLIMIT_CPU,(limit,limit+2))
    with f.open('w') as out:
        q=subprocess.run([ecm,*opts],env=env,input=str(N)+'\n',text=True,stdout=out,stderr=subprocess.STDOUT,preexec_fn=cap)
    d=resource.getrusage(resource.RUSAGE_CHILDREN);txt=f.read_text();matches=re.findall(r'Factor found .*?:\s*(\d+)',txt,re.I)
    factors=[int(x) for x in matches if 1<int(x)<N and N%int(x)==0];rec=dict(tag=tag,N=str(N),argv=opts,limitCPU=limit,CPU=d.ru_utime+d.ru_stime-c.ru_utime-c.ru_stime,wall=time.monotonic()-w,returncode=q.returncode,completedStage2=txt.count('Step 2 took'),factors=factors)
    (H/(tag+'.json')).write_text(json.dumps(rec,indent=1)+'\n');print(json.dumps(rec),flush=True)
    if q.returncode not in (0,2,6,8,10,14,-24,-9):raise RuntimeError(f'{q.returncode}: '+txt[-500:]);
    return factors

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('lane',choices=['pm','ecm','deeper','high']);p.add_argument('--ecm',default=shutil.which('ecm') or '/mnt/e/PerfectNumbers/research_night/close/tools/local/usr/bin/ecm');a=p.parse_args();env=os.environ.copy();lib=Path(a.ecm).parent.parent/'lib/x86_64-linux-gnu';env['LD_LIBRARY_PATH']=str(lib)+':'+env.get('LD_LIBRARY_PATH','')
    if a.lane=='pm':
        # Probe beyond the previously tried B1=3e6/B2=8e8. Every prime
        # divisor has 23|(p-1); preload 23 to include one extra factor thereof.
        for tag,opts,cap in [('Pm',['-pm1','-x0','2','-go','23','18000000','3500000000'],150),('Pp',['-pp1','-x0','7','14000000','2500000000'],130)]:
            if run(tag,opts,cap,a.ecm,env):break
    elif a.lane=='deeper':
        for tag,opts in [('PmLarge',['-pm1','-x0','2','-go','23','200000000','400000000000']),('PpAlt',['-pp1','-x0','17','110000000','160000000000'])]:
            if run(tag,['-maxmem','192',*opts],110,a.ecm,env):break
    else:
        # Distinct replayable Suyama curves, no RNG and no restart from prior runs.
        high=a.lane=='high';left=240 if high else 300;prefix='High' if high else 'Ecm'
        for j in range(8 if high else 20):
            if left<8:break
            opts=['-sigma',str((2026120290 if high else 2026120200)+j),'-maxmem','192',*(['15000000','8000000000'] if high else ['3000000','1100000000'])]
            if run(prefix+str(j),opts,int(left),a.ecm,env):break
            left-=json.loads((H/(prefix+str(j)+'.json')).read_bytes())['CPU']
