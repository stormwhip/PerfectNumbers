"""Extra pivots with no frozen exhaustive first-fibre complement. Auxiliary only."""
from pathlib import Path
from math import gcd,isqrt
import argparse,json,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));from Check import P,hist,load,U
B=P.B

def main():
 rows=load(H.parent/'Rows.json'); cert=load(U/'PivotInputs.json')['pratt']|load(H/'ExtraPratt.json')|load(H/'MorePratt.json');prime=P.primes(cert);history=hist(); history.update({'31:268':(3229,[]),'3:6':(1093,[]),'19:276':(1176672733,[]),'7:12':(16148168401,[]),'19:46':(P.G(19,46),[])})
 extra={(7,34):[2127431041],(7,600):[1682801],(7,24):[31280679788951]};out={}
 for row in rows:
  p,e=row['key'];a0=P.G(p,e);banned=set(row['forbidden']);ts=set(map(int,row['small_factor_valuations']))|set(extra.get((p,e),[]));k=f'{p}:{e}';
  if row['root_output_prime']:ts.add(a0)
  for t in sorted(ts):
   if t%4!=1 or t==history.get(k,(0,None))[0]:continue
   assert prime(t) and a0%t==0 and t not in banned;a=P.vp(a0,t);fs=[];raw=[];f=1;g=cert[str(t)][0] if str(t) in cert else next(g for g in range(2,t) if len({pow(g,i,t) for i in range(t-1)})==t-1)
   while p**e*(a0//t**a)*t**f<=B:
    if f>=a:
     X=p**e*t**f;s=a0*P.G(t,f);D=P.strip(P.strip(s//2,p),t);assert s%4==2
     if not any(s%r==0 for r in banned) and P.vp(s,p)<=e and X*D<=B and s<=2*X:fs.append(f);raw.append((X,D,P.vp(s,p)))
    f+=4
   orders=[o for o in range(3,5101,2) if (t-1)%o==0];w=min([16]+[o-1 for o in orders]);
   while t<=5100 and 3**(t-1)<t**w:w-=1
   ts1=P.loss_table(t,g,max(fs)-a,w,banned|{p,t}) if fs and max(fs)>a else [];ts1=[r for r in ts1 if isqrt(r[0])**2!=r[0]];zs={}
   for f,(X,D,b) in zip(fs,raw):
    d=f-a;F=P.correction(ts1,t,w,d);h1=X*t**(w*d)*F.denominator;h2=X*D*t**((w-1)*d)*F.denominator;z=max(X*D,(h1+F.numerator-1)//F.numerator,(h2+p**(e-b)*F.numerator-1)//(p**(e-b)*F.numerator));zs[f]=[len(str(z))-1,z>B]
   out[f'{p}:{e}:{t}']={'weight':w,'orders':orders,'losses':ts1,'direct_firsts':zs};print(p,e,t,len(fs),sum(v[1] for v in zs.values()),flush=True)
 return out
if __name__=='__main__':
 if not __debug__:raise SystemExit('no -O')
 a=argparse.ArgumentParser();a.add_argument('--write',action='store_true');arg=a.parse_args();res=main();s=json.dumps(res,separators=(',',':'))+'\n';path=H/'More.json'
 if arg.write:path.write_text(s)
 else:assert json.loads(s)==load(path)
