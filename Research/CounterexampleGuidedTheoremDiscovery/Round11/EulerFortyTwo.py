"""Assisted exact h42 ord-pivot k4,k6 only: compulsory factoring, witness growth, offline LowTwo packet."""
import argparse,json,sys
from pathlib import Path
from math import gcd
from subprocess import run
from time import perf_counter
HERE=Path(__file__).resolve().parent; R=HERE.parent
sys.path.insert(0,str(R/'Round10'))
from TwoEulerScreen import exact,Z
from TwoSixteen import C,B,derive,child_domain,verify,Trial,grow,score,compact,read,store,GP,factors,ecm,isprime
T=('4','6')

def main():
 sys.set_int_max_str_digits(0); p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('profile','direct','split','pack'));p.add_argument('--k',choices=T);p.add_argument('--seconds',type=float,default=45);p.add_argument('--only',type=int,nargs='+');p.add_argument('--b1',type=int,default=115000);p.add_argument('--curves',type=int,default=125);a=p.parse_args(); now=perf_counter();_,b,outer,_=exact(); rows=outer['42'];b,l=derive(rows,b);assert not l['reason']; known=read(R/'Round10'/'TwoEulerNestedH42.json'); q=known['pivot']; ds,tail=child_domain(rows,b,q);assert list(map(int,ds))==known['domain'] and tail==known['tail']
 if a.mode!='pack':
  k=a.k; assert k in T; rr=ds[k];bb,ll=derive(rr,b);assert not ll['reason']; st=C.State(rr,absent=bb[1:]); tag=f'EulerFortyTwo{k}'; dst=HERE/f'{tag}Direct.json'; old=(read(dst) if dst.exists() else known['cases'][k])['forest']; bank=HERE/f'{tag}Factors.json'; axes=HERE/f'{tag}Profile.json'
  cfg=argparse.Namespace(**read(R/'Round3'/'SevenTrialF2.json')['config']); cfg.factor_source=[R/'Round3'/'SevenSharedFactors.json',R/'Round6'/'LowTwoFactors.json',R/'Round9'/'AssistTwoFactors.json'];cfg.resume=False;cfg.preserve=True;cfg.head=96;cfg.limit=13000;cfg.bits=1650;cfg.rounds=125;cfg.witnesses=1200;cfg.lookahead=4
  if bank.exists():cfg.factor_source.append(bank)
  tr=Trial(cfg)
  if a.mode=='profile':
   roots=set(old['roots']); res=st.D; book=read(bank) if bank.exists() else {}; steps=[]
   for z in roots:
    while res%z==0:res//=z
   v,fo,m=score(st,old,True); work=[]
   for z,e in rr:
    nn=gcd(C.sigma(z,e),res)
    if nn>1 and isprime(nn):book.setdefault(f'{z},{e}',[]).append(nn);roots.add(nn)
    work.extend((True,z,e,s)for s in factors(z,e,nn))
   work.extend((False,z,e,s)for z,e,f in sorted(fo.witness(m),key=lambda w:-w[2])[:7] for s in factors(z,e,f))
   for forced,z,e,n in list(dict.fromkeys(work))[:10]:
    t=perf_counter(); out=ecm(z,e,n,a.seconds if forced else 6,a.curves if forced else 36,a.b1 if forced else 30000);steps.append([forced,z,e,n.bit_length(),sorted(out),round(perf_counter()-t,3)]);print(k,steps[-1],flush=True)
    if out:
     key=f'{z},{e}';book[key]=sorted(set(book.get(key,[]))|out);roots.update(p for p in out if st.D%p==0 and p not in st.rows and p not in st.bad)
   out=[]
   for z in sorted(roots,reverse=True)[:8]:
    qq,t=child_domain(rr,bb,z);out.append({'pivot':z,'domain':list(map(int,qq)),'tail':t})
   out.sort(key=lambda s:len(s['domain']));store(bank,book);store(axes,{'rows':rr,'bans':bb,'old_floor':len(str(v))-1,'axes':out,'steps':steps,'seconds':round(perf_counter()-now,3)});print('axes',k,[(len(i['domain']),i['pivot']) for i in out],flush=True)
  elif a.mode=='direct':
   u=grow(tr,rr,bb,old,a.seconds);store(dst,u);print(k,u['floor'],u['strict_hint'],u['seconds'],flush=True)
  else:
   d=read(axes)['axes'][0]; z=d['pivot']; qq,t=child_domain(rr,bb,z);assert list(map(int,qq))==d['domain'] and t==d['tail'];path=HERE/f'{tag}Split.json'; o=read(path) if path.exists() else {**d,'cases':{}}
   if len(qq)>20 and not a.only:raise ValueError('wide exact split')
   for j,r0 in qq.items():
    if a.only and int(j) not in a.only:continue
    b0,l=derive(r0,bb); prev=o['cases'].get(j,{})
    if l['reason'] or prev.get('strict_hint'):continue
    u=grow(tr,r0,b0,prev.get('forest',old),a.seconds);o['cases'][j]=u;store(path,o);print(k,j,u['floor'],u['strict_hint'],u['seconds'],flush=True)
 else:
  cases={};want={q};have={}
  def leaf(r,b,u):
   f=compact(r,b,u['forest'],128);want.update(q for q in f['roots']+[q for q,z in f['owners']] if q>=2**64);return f
  for k in T:
   rr=ds[k];bb,l=derive(rr,b);assert not l['reason'];path=HERE/f'EulerFortyTwo{k}Direct.json'
   if path.exists() and (d:=read(path))['strict_hint']:cases[k]=leaf(rr,bb,d);continue
   sp=HERE/f'EulerFortyTwo{k}Split.json'
   if not sp.exists():continue
   d=read(sp);z=d['pivot'];ns,tl=child_domain(rr,bb,z);assert list(map(int,ns))==d['domain'] and tl==d['tail']; sub={}
   for j,r0 in d['cases'].items():
    if r0['strict_hint']:
     b0,l=derive(ns[j],bb);assert not l['reason'];sub[j]=leaf(ns[j],b0,r0)
   if sub:
    cases[k]={'pivot':z,'cases':sub}
    if z>=2**64:want.add(z)
  if not cases:print('no strict candidates');return
  for d in ('Round6','Round9','Round10','Round11'):
   for f in (R/d).glob('*Packet.json'):have.update({x:c for x,c in read(f).get('ecpp',{}).items() if int(x) in want})
  missing=sorted(want-set(map(int,have)));print('mint',len(missing),flush=True)
  for i in range(0,len(missing),12):
   ba=missing[i:i+12];cp=run(['wsl','-d','Ubuntu','--',GP,'-fq','-s','128M'],input='default(nbthreads,1);\n'+''.join(f'print(primecert({x}));\n'for x in ba),text=True,capture_output=True,timeout=120,check=True); c=[json.loads(l)for l in cp.stdout.splitlines() if l.startswith('[')];assert [r[0][0]for r in c]==ba;have.update({str(r[0][0]):r for r in c})
  f=HERE/'EulerFortyTwoPending.json';store(f,{'key':[7,24],'first':2,'cases':{'1':{'pivot':Z,'cases':{'42':{'pivot':q,'cases':cases}}}},'ecpp':have});rp=verify(f);f.replace(HERE/'EulerFortyTwoPacket.json');store(HERE/'EulerFortyTwoReceipt.json',rp);print('represented',list(cases),round(perf_counter()-now,3),flush=True)
if __name__=='__main__':main()
