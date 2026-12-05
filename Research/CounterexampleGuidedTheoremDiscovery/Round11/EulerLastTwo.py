"""Alternative compulsory sixth-axis search in h2:k16, exact l2/l12 only."""
import json,sys,argparse
from math import gcd
from pathlib import Path
from time import perf_counter
from subprocess import run
HERE=Path(__file__).resolve().parent;R=HERE.parent
from EulerNarrow import setup,build,score,grow,C,derive,child_domain,read,store,exact,R10
from EulerFortyTwo import ecm,factors,isprime,compact,verify,GP,Z
T=('2','12')

def seeds():
 rr,b,_=setup(2,16); d=read(HERE/'EulerNarrowH2K16Split.json'); q=d['pivot']; ds,t=child_domain(rr,b,q); assert q==563514557 and d['domain']==list(map(int,ds)) and d['tail']==t; return b,d,ds

def main():
 sys.set_int_max_str_digits(0); ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('mode',choices=('profile','split','direct','pack'));ap.add_argument('--l',choices=T);ap.add_argument('--seconds',type=float,default=36);ap.add_argument('--b1',type=int,default=230000);ap.add_argument('--curves',type=int,default=112);ap.add_argument('--only',type=int,nargs='+');a=ap.parse_args();t=perf_counter(); b,d,ds=seeds()
 if a.mode!='pack':
  l=a.l;assert l in T; rr=ds[l]; bb,x=derive(rr,b);assert not x['reason'];s=C.State(rr,absent=bb[1:]);f=d['cases'][l]['forest']; path=HERE/f'EulerLastTwoL{l}Profile.json'; bank=HERE/f'EulerLastTwoL{l}Factors.json'
  if a.mode=='profile':
   roots=set(f['roots']);rem=s.D; out={}; tests=[]
   for p in roots:
    while rem%p==0:rem//=p
   for q,e in rr:
    nn=gcd(rem,C.sigma(q,e)); hit={nn} if nn>1 and isprime(nn) else set()
    for n in factors(q,e,nn):
     tt=perf_counter(); p=ecm(q,e,n,a.seconds,a.curves,a.b1); tests.append([q,e,n.bit_length(),sorted(p),round(perf_counter()-tt,3)]);print(l,tests[-1],flush=True);hit.update(p)
    if hit:out[f'{q},{e}']=sorted(hit);roots.update(p for p in hit if p not in s.rows and s.D%p==0 and p not in s.bad)
   ax=[]
   for q in sorted(roots,reverse=True)[:9]:
    zz,zt=child_domain(rr,bb,q); ax.append({'pivot':q,'domain':list(map(int,zz)),'tail':zt})
   ax.sort(key=lambda a:len(a['domain']));store(path,{'l':l,'tests':tests,'axes':ax,'seconds':round(perf_counter()-t,3)});store(bank,out);print(l,[(len(x['domain']),x['pivot']) for x in ax],flush=True)
  elif a.mode=='direct':
   assert l=='12'
   prev=HERE/f'EulerLastTwoL{l}Direct.json'; f=read(prev)['forest'] if prev.exists() else f
   tr=build();tr.a.head=96;tr.a.limit=13000;tr.a.bits=1650;tr.a.rounds=130
   w=HERE/'EulerLastTwoWitness.json'
   if w.exists():
    for q,e,_,values,_ in read(w)[l]['logs']:
     k=f'{q},{e}';tr.factbook[k]=sorted(set(tr.factbook.get(k,()))|set(values))
   ret=grow(tr,rr,bb,f,a.seconds);store(prev,ret);print(l,ret['floor'],ret['strict_hint'],ret['seconds'],flush=True)
  else:
   ax=read(path)['axes'][0];q=ax['pivot'];zz,zt=child_domain(rr,bb,q);assert ax['domain']==list(map(int,zz)) and ax['tail']==zt
   if len(zz)>20 and not a.only:raise ValueError('wide optional split requires explicit bounded samples')
   dest=HERE/f'EulerLastTwoL{l}Split.json'; report=read(dest) if dest.exists() else {**ax,'cases':{}}
   tr=build();tr.a.head=96
   for k,v in read(bank).items():tr.factbook[k]=sorted(set(tr.factbook.get(k,()))|set(v))
   for m,rs in zz.items():
    if a.only and int(m) not in a.only:continue
    ba,ll=derive(rs,bb); old=report['cases'].get(m,{});
    if ll['reason'] or old.get('strict_hint'):continue
    p=grow(tr,rs,ba,old.get('forest',f),a.seconds);report['cases'][m]=p;store(dest,report);print(l,m,p['floor'],p['strict_hint'],p['seconds'],flush=True)
 else:
  cases={};need=set();have={}; q=read(R10/'TwoEulerNestedH2.json')['pivot']
  if q>=2**64:need.add(q)
  for l in ('12',):
   direct=HERE/f'EulerLastTwoL{l}Direct.json'
   if direct.exists() and (u:=read(direct))['strict_hint']:
    rr=ds[l];bb,_=derive(rr,b);f=compact(rr,bb,u['forest'],128);cases[l]=f
    need.update(p for p in f['roots']+[p for p,z in f['owners']] if p>=2**64)
    continue
   sf=HERE/f'EulerLastTwoL{l}Split.json'
   if not sf.exists():continue
   r=read(sf);w=r['pivot'];rr=ds[l];bb,_=derive(rr,b);sub,tt=child_domain(rr,bb,w); assert r['domain']==list(map(int,sub)) and r['tail']==tt
   cc={}
   for k,v in r['cases'].items():
    if v['strict_hint']:
     b0,loc=derive(sub[k],bb);assert not loc['reason'];f=compact(sub[k],b0,v['forest'],128);cc[k]=f;need.update(p for p in f['roots']+[p for p,z in f['owners']] if p>=2**64)
   if cc:
    if w>=2**64:need.add(w)
    cases[l]={'pivot':w,'cases':cc}
  if not cases:print('no proof subset');return
  for name in ('Round6','Round9','Round10','Round11'):
   for p in (R/name).glob('*Packet.json'):have.update({k:v for k,v in read(p).get('ecpp',{}).items() if int(k) in need})
  missing=sorted(need-set(map(int,have)))
  for i in range(0,len(missing),12):
   arr=missing[i:i+12];cp=run(['wsl','-d','Ubuntu','--',GP,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({p}));\n'for p in arr),capture_output=True,text=True,timeout=120,check=True); zz=[json.loads(s) for s in cp.stdout.splitlines() if s.startswith('[')];assert [z[0][0]for z in zz]==arr;have.update({str(z[0][0]):z for z in zz})
  pkt={'key':[7,24],'first':2,'cases':{'1':{'pivot':Z,'cases':{'2':{'pivot':q,'cases':{'16':{'pivot':d['pivot'],'cases':cases}}}}}},'ecpp':have}; f=HERE/'EulerLastTwoPending.json';store(f,pkt);out=verify(f);f.replace(HERE/'EulerLastTwoPacket.json');store(HERE/'EulerLastTwoReceipt.json',out);print(list(cases),round(perf_counter()-t,3),flush=True)
if __name__=='__main__':main()
