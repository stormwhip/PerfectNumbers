"""External integer factor hints; no primality assertion based on a provider."""
from pathlib import Path
import json,sys,concurrent.futures,subprocess
H=Path(__file__).resolve().parent
rows=[(398581,103,1),(398581,109,1),(398581,151,1),(1093,157,2035349),(2035349,47,1),(1093,257,1)]
def worker(z):
    p,l,d=z;n=(p**l-1)//(p-1)//d;tools='Research/DualKeyBreakthrough2400/B/Tools';cmd=['wsl','-e','timeout','1200','env',f'LD_LIBRARY_PATH={tools}/usr/lib/x86_64-linux-gnu',tools+'/usr/bin/ecm','-q','-one','-c','250','50000'];r=subprocess.run(cmd,input=str(n)+'\n',capture_output=True,text=True);print('ECM',p,l,'code',r.returncode,'factors',r.stdout.strip() if len(r.stdout.split())>1 else 'none',flush=True)
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(3) as ex:list(ex.map(worker,rows[:]))
