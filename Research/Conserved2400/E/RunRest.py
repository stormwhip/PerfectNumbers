"""Fresh process per new f=1,16,22 secondary witness to keep reproducibility. Formal outputs named Growth-f-k.json; never accept discovery values as proofs."""
from pathlib import Path
import sys,json,subprocess
sys.path.insert(0,str(Path(__file__).parent));from Shortlist import D,Q,T,known,child_domain
if __name__=='__main__':
 f=int(sys.argv[1]);base=json.loads((D/'Axis.json').read_bytes());ex=json.loads((D/'Additional.json').read_bytes());ks=sorted(set(map(int,child_domain([(7,34),(T,f)],(19,),Q[f])[0]))-set(known[f])-set(map(int,base[str(f)]))-set(map(int,ex[str(f)])));print('OPEN',f,ks,flush=True)
 for k in (ks if len(sys.argv)<3 else [v for v in ks if v>=int(sys.argv[2])]):
  r=subprocess.run([sys.executable,'-B','-X','int_max_str_digits=0',str(D/'Grow.py'),str(f),str(k)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,check=True);last=r.stdout.decode().splitlines()[-1];print('ITEM',f,k,last,flush=True)
