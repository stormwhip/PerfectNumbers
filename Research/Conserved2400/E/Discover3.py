"""Find complete available subfactorizations of sigma(3^h) for individual remaining odd-perfect subrows. All hints re-proved."""
from pathlib import Path
import sys,json,sympy as sp,requests,concurrent.futures as cf
from functools import cache
H=Path(__file__).resolve().parent
hs=[12,16,18,22,28,36,40,42,52,58,60,66,70,78,88,100,102,130,136,150]
if __name__=='__main__':
 X=sp.Symbol('x');inds=sorted(set(int(d) for h in hs for d in sp.divisors(h+1) if d>1));out={}
 def item(d):
  n=int(sp.cyclotomic_poly(d,X).subs(X,3));fs=set(sp.factorint(n,limit=50000));
  try:fs|={int(p) for p,e in requests.get('https://factordb.com/api',params={'query':str(n)},timeout=9).json()['factors']}
  except Exception:pass
  return str(d),sorted(p for p in fs if n%p==0 and sp.isprime(p))
 out=dict(cf.ThreadPoolExecutor(4).map(item,inds));(H/'Small3Bank.json').write_text(json.dumps(out,indent=1)+'\n');print([len(str(p)) for fs in out.values() for p in fs if p>=2**64]);
 import subprocess
 ps=sorted({p for fs in out.values() for p in fs if p>=2**64});cmd='default(parisizemax,1000000000);\n'+''.join('print(primecert(%d));\n'%p for p in ps);gp='./Research/Conserved2400/E/Discovery/pkg/usr/bin/gp-2.17';r=subprocess.run(['wsl','-d','Ubuntu','--',gp,'-fq'],input=cmd,text=True,encoding='ascii',errors='replace',capture_output=True,check=True);rows=[json.loads(s) for s in r.stdout.splitlines() if s.startswith('[[')];assert len(rows)==len(ps);(H/'Small3Chains.json').write_text(json.dumps({str(c[0][0]):c for c in rows},separators=(',',':'))+'\n');print('DONE',len(ps),flush=True)
