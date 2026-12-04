"""Optional ECM for stubborn outgoing residuals; local hints only."""
import os,json,subprocess,re,sys,math
from pathlib import Path
H=Path(__file__).resolve().parent;w=H/'Work/ecm';env=dict(os.environ,LD_LIBRARY_PATH=str(w/'usr/lib/x86_64-linux-gnu'));path=H/'Factors.json';d=json.loads(path.read_text()) if path.exists() else {};bn=json.loads((H/'Bank.json').read_text());A=877121779867765511
for curves,bound in [(50,2000),(120,11000),(200,50000)]:
    for key in [f'{A} 16',f'{A} 18',*[k for k in bn if len(k)<16]]:
        nums=set(bn[key])|set(d.get(key,[]));known=set();S=(int(key.split()[0])**(int(key.split()[1])+1)-1)//(int(key.split()[0])-1)
        for n in sorted(nums):
            n=math.gcd(n,S)
            if n<=1:continue
            while S%n==0:S//=n
            if n.bit_length()<60 or n.bit_length()>1300 or pow(2,n-1,n)==1:continue
            if n not in bn[key] and n not in d.get(key,[]):continue
            cmd=[str(w/'usr/bin/ecm'),'-q','-c',str(curves),str(bound)]
            try:run=subprocess.run(cmd,input=str(n).encode()+b'\n',capture_output=True,env=env,timeout=35)
            except subprocess.TimeoutExpired:continue
            found=[int(x) for x in re.findall(rb'\d+',run.stdout) if 1<int(x)<n and n%int(x)==0]
            if found:
                known.update(found);d[key]=sorted(set(d.get(key,[]))|known);path.write_text(json.dumps(d,separators=(',',':')));print(key,len(str(n)),[len(str(f)) for f in found],flush=True)
