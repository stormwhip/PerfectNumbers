"""Discovery only: fetch factor hints at exact cyclotomic blocks. Verification never imports this."""
import sys,json,requests,concurrent.futures as cf,sympy as s
from pathlib import Path
T=77192844961;Q=369182413416614361459515514121;R=2127431041
x=s.Symbol('x');ds={Q:[2,5,7],R:[2,5,7,13,17,19,23,29,31],T:[25]};jobs=[(p,d,int(s.cyclotomic_poly(d,x).subs(x,p))) for p in ds for d in ds[p]]
def work(job):
 p,d,n=job
 facts={int(q) for q in s.factorint(n,limit=100000) if s.isprime(q)}
 try:
  data=requests.get('https://factordb.com/api',params={'query':str(n)},timeout=6).json();facts|={int(q) for q,e in data['factors'] if s.isprime(int(q))}
 except Exception:pass
 print(p,d,sorted(facts),flush=True);return (f'{p}:{d}',sorted(facts))
if __name__=='__main__':
 out=dict(cf.ThreadPoolExecutor(2).map(work,jobs));Path(__file__).with_name('Factors.json').write_text(json.dumps(out,indent=1)+'\n')
