"""Optional WSL ECPP and ECM on current minimizing escape branches, never a proof premise."""
from Core import *
import os,subprocess,sys,re,struct,mmap
sys.path.insert(0,str(H.parent/'H4Next'));import Bank as bk
from functools import cache
sp=sys.argv[1];file=H/f'Tree-{sp}.json'; b=load(file);gp=H.parent/'H4Next/Work/pari/usr/bin/gp';ec=H.parent/'H4Next/Work/ecm/usr';env=dict(os.environ,LD_LIBRARY_PATH=str(ec/'lib/x86_64-linux-gnu'));vn=set(roots0)|{c for c,z in b['edges']}|set(map(int,sp))
@cache
def factor(n):
 if n<2:return []
 if n<2**64:
  return [n] if ispr(n) else []
 if all(pow(a,n-1,n)==1 for a in (2,3,5)):
  if n.bit_length()>1100:return []
  if str(n) not in b['ecpp']:
   try:rows=json.loads(subprocess.run([gp,'-fq','-s','128M'],input=f'print(primecert({n}))\n'.encode(),capture_output=True,timeout=12).stdout)
   except (ValueError,subprocess.TimeoutExpired):return []
   if not isinstance(rows,list) or rows[0][0]!=n:return []
   b['ecpp'][str(n)]=rows
  return [n]
 if n.bit_length()>1300:return []
 try:q=subprocess.run([ec/'bin/ecm','-q','-c','15','5000'],env=env,input=(str(n)+'\n').encode(),capture_output=True,timeout=8).stdout
 except subprocess.TimeoutExpired:return []
 for r in map(int,re.findall(rb'\d+',q)):
  if 1<r<n and n%r==0:return factor(r)+factor(n//r)
 return []
def ispr(n):
 if n%2==0:return n==2
 d=n-1;t=0
 while d%2==0:d//=2;t+=1
 for a in (2,325,9375,28178,450775,9780504,1795265022):
  if a%n and pow(a,d,n)!=1 and all(pow(a,d<<k,n)!=n-1 for k in range(t)):return False
 return True
F=H.parent/'H30Factors';hints=load(F/'Hints.json');regs=load(F/'Ecpp.json');
for key,ys in hints.items():
 z,k=map(int,key.split());s=sig(z,k)
 for q in ys:
  if z not in vn or q in vn or q in (2,7,19,P) or q>=Q0 or D%q==0 or s%q:continue
  if q>=2**64 and str(q) not in regs and str(q) not in b['ecpp']:continue
  if q<2**64 and not ispr(q):continue
  if str(q) in regs:b['ecpp'][str(q)]=regs[str(q)]
  vn.add(q);b['edges'].append([q,z])
seen=set();ex=tuple((int(z),int(k)) for z,k in zip(sys.argv[2::2],sys.argv[3::2]));
for it in range(140):
 m,ks=run(b,sp,20,ex,True);ds=set(ks)|set(ex);work=sorted(ds-seen,reverse=True);print(sp,it,len(b['edges']),len(str(m))-1,len(work),flush=True)
 file.write_text(json.dumps(b,separators=(',',':'))+'\n');
 if not work or m>B:break
 for z,k in work:
  seen.add((z,k));s=sig(z,k)
  for v in bk.factors(z,k):
   if v in vn:continue
   for q in factor(v):
    if q not in vn and q not in (2,7,19,P) and q<Q0 and D%q and s%q==0:
     vn.add(q);b['edges'].append([q,z])
