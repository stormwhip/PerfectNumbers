"""Targeted LowTwo g1:h46/h60 witness/mandatory factoring and cold packets."""
import argparse,json,sys
from pathlib import Path
from math import gcd
from subprocess import run
from time import perf_counter
HERE=Path(__file__).resolve().parent
R=HERE.parent
from TwoEulerScreen import exact,Z
from TwoSixteen import C,B,BASE,P,FIRST,derive,child_domain,verify,Trial,grow,score,compact,read,store,GP,factors,ecm,isprime
TARGET=('46','60')

def main():
 sys.set_int_max_str_digits(0); p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('profile','direct','split','pack'));p.add_argument('--h',choices=TARGET);p.add_argument('--seconds',type=float,default=35);p.add_argument('--only',type=int,nargs='+');p.add_argument('--pivot',type=int);a=p.parse_args(); t=perf_counter(); _,ban,ds,_=exact(); screen=read(HERE/'TwoEulerScreen.json')
 if a.mode!='pack':
  h=a.h;assert h in TARGET; r=ds[h]; b,l=derive(r,ban);assert not l['reason'];s=C.State(r,absent=b[1:]);stem=f'TwoEulerMid{h}'; dst=HERE/f'{stem}Direct.json'; prior=(read(dst) if dst.exists() else screen['cases'][h])['forest']; book=HERE/f'{stem}Factors.json'; profile=HERE/f'{stem}Profile.json'
  c=argparse.Namespace(**read(R/'Round3'/'SevenTrialF2.json')['config']);c.factor_source=[R/'Round3'/'SevenSharedFactors.json',R/'Round6'/'LowTwoFactors.json',R/'Round9'/'AssistTwoFactors.json'];c.resume=False;c.preserve=True;c.head=96;c.limit=11000;c.bits=1550;c.rounds=110;c.witnesses=1000;c.lookahead=4
  if book.exists():c.factor_source.append(book)
  tr=Trial(c)
  if a.mode=='profile':
   old=set(prior['roots']); rem=s.D; v,fo,mark=score(s,prior,True); bank=read(book) if book.exists() else {}; logging=[]
   for q in old:
    while rem%q==0:rem//=q
   todo=[(True,q,e,n) for q,e in r for n in factors(q,e,gcd(C.sigma(q,e),rem))]
   todo += [(False,q,e,n) for q,e,f in sorted(fo.witness(mark),key=lambda w:-w[2])[:6] for n in factors(q,e,f)]
   for mandatory,q,e,n in list(dict.fromkeys(todo))[:9]:
    tt=perf_counter(); out=ecm(q,e,n,a.seconds if mandatory else 6,125 if mandatory else 36,115000 if mandatory else 22000); logging.append([mandatory,q,e,n.bit_length(),sorted(out),round(perf_counter()-tt,3)]); print(h,logging[-1],flush=True)
    if out:
     k=f'{q},{e}';bank[k]=sorted(set(bank.get(k,[]))|out);old.update(z for z in out if s.D%z==0 and z not in s.rows and z not in s.bad)
   rank=[]
   for q in sorted(old,reverse=True)[:8]:
    ds2,t2=child_domain(r,b,q);rank.append({'pivot':q,'domain':list(map(int,ds2)),'tail':t2})
   rank.sort(key=lambda x:len(x['domain']));store(profile,{'h':h,'bans':b,'logging':logging,'axes':rank,'seconds':round(perf_counter()-t,3)});store(book,bank); print(h,[(len(x['domain']),x['pivot'])for x in rank],flush=True)
  elif a.mode=='direct':
   x=grow(tr,r,b,prior,a.seconds);store(dst,x);print(h,x['floor'],x['strict_hint'],x['seconds'],flush=True)
  else:
   q=a.pivot or read(profile)['axes'][0]['pivot'];assert s.D%q==0 and tr.primehint(q); zz,tt=child_domain(r,b,q);path=HERE/f'{stem}Split.json';x=read(path) if path.exists() else {'pivot':q,'domain':list(map(int,zz)),'tail':tt,'cases':{}}
   assert q==x['pivot'] and list(map(int,zz))==x['domain'] and tt==x['tail']
   if len(zz)>25 and not a.only:raise ValueError('wide split requires explicit subset')
   for k,r0 in zz.items():
    if a.only and int(k) not in a.only:continue
    bb,ll=derive(r0,b);last=x['cases'].get(k,{})
    if ll['reason'] or last.get('strict_hint'):continue
    z=grow(tr,r0,bb,last.get('forest',prior),a.seconds);x['cases'][k]=z;store(path,x);print(h,k,z['floor'],z['strict_hint'],z['seconds'],flush=True)
 else:
  cases={};want=set();have={}
  def leaf(r,b,u):
   f=compact(r,b,u['forest'],128);want.update(q for q in f['roots']+[q for q,z in f['owners']] if q>=2**64);return f
  for h in TARGET:
   r=ds[h]; b,_=derive(r,ban); f=HERE/f'TwoEulerMid{h}Direct.json'
   if f.exists() and (u:=read(f))['strict_hint']: cases[h]=leaf(r,b,u);continue
   f=HERE/f'TwoEulerMid{h}Split.json'
   if not f.exists():continue
   x=read(f);q=x['pivot'];rr,tt=child_domain(r,b,q); assert x['domain']==list(map(int,rr)) and x['tail']==tt
   subs={}
   for k,u in x['cases'].items():
    if u['strict_hint']:
     bb,l=derive(rr[k],b);assert not l['reason'];subs[k]=leaf(rr[k],bb,u)
   if subs:
    if q>=2**64:want.add(q)
    cases[h]={'pivot':q,'cases':subs}
  if not cases: print('no strict subset');return
  for tag in ('Round4','Round5','Round6','Round9','Round10'):
   for path in (R/tag).glob('*Packet.json'):have.update({q:c for q,c in read(path).get('ecpp',{}).items() if int(q) in want})
  missing=sorted(want-set(map(int,have)))
  for i in range(0,len(missing),12):
   batch=missing[i:i+12];cp=run(['wsl','-d','Ubuntu','--',GP,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({q}));\n' for q in batch),capture_output=True,text=True,timeout=120,check=True); chains=[json.loads(s) for s in cp.stdout.splitlines() if s.startswith('[')];assert [c[0][0] for c in chains]==batch;have.update({str(c[0][0]):c for c in chains})
  x=HERE/'TwoEulerMidPending.json';store(x,{'key':[7,24],'first':2,'cases':{'1':{'pivot':Z,'cases':cases}},'ecpp':have}); u=verify(x);x.replace(HERE/'TwoEulerMidPacket.json');store(HERE/'TwoEulerMidReceipt.json',u);print('third heights represented',list(cases),'wall',round(perf_counter()-t,3),flush=True)
if __name__=='__main__':main()
