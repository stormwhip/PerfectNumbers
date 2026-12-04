"""Generate/replay complete exponent splits, with explicit open leaves where capped."""
import argparse,json,sys
from pathlib import Path
from math import prod,gcd
sys.path.insert(0,str(Path(__file__).resolve().parent));import Engine as X
C=X.C;B=X.B;H=X.H

def choices(f):
 s=f.s;plain={q:f.node(q,k,0) for q,k in f.c.items()};flex={q:f.node(q,k,1) for q,k in f.c.items()};allprod=f.base*prod(plain.values());opts=[]
 for q in sorted(f.c,reverse=True):
  if q<50 and len(opts)>0:continue
  both=allprod//plain[q];rel=min([both]+[both//plain[p]*flex[p] for p in plain if p!=q]);k=f.c[q];xs=[]
  for step in (2,4):
   if step==4 and (s.fixed_euler or not C.euler(q,s.bad)):continue
   e=k+((int(step==4)-k)%step);other=both if step==4 else rel
   while q**e*other<=B:
    if C.permitted(q,e,s.bad):
     t=C.sig_odd(q,e);v=q**e*C.nonsupport(t,f.U);d=s.S*t
     if v*other<=B and all(d%p**(a+1) for p,a in s.rows.items()):
      ks=[(p,C.valuation(t,p)) for p in f.kids[q] if t%p==0];cp=[f.node(p,c,0) for p,c in ks];w=v*prod(cp)
      lb=w*other
      if step==2 and not s.fixed_euler:
       lb=min([lb]+[w//val*f.node(p,c,1)*both for (p,c),val in zip(ks,cp)])
      if lb<=B:xs.append(e)
    e+=step
    if len(xs)>8:break
   if len(xs)>8:break
  if len(xs)<=8:opts.append((len(xs),-q,q,sorted(xs)))
  if opts and opts[-1][0]==0:break
 return min(opts)[2:] if opts else None

def tree(b,rows,depth,cap,stats):
 stats['nodes']+=1
 f=X.forest(b,rows)
 if not f or f.lower()[0]>B:return 0
 if depth<=0 or stats['nodes']>=cap:return None
 ch=choices(f)
 if ch is None:return None
 q,es=ch
 return [q,[[e,tree(b,rows+((q,e),),depth-1,cap,stats)] for e in es]]

def closed(t):return t==0 or t is not None and all(closed(c) for e,c in t[1])

def verify(b,rows,t):
 if t is None:return
 f=X.forest(b,rows)
 if t==0:assert not f or f.lower()[0]>B;return
 q,kids=t;assert q in f.c and not X.state(b,rows).conflict and f.lower()[0]<=B
 choice=choices(f);assert choice is not None and choice[0]==q and choice[1]==[e for e,c in kids]
 for e,c in kids:verify(b,rows+((q,e),),c)

def main():
 cli=argparse.ArgumentParser();cli.add_argument('--write',action='store_true');cli.add_argument('--cap',type=int,default=120);cli.add_argument('--depth',type=int,default=6);cli.add_argument('--support',choices=list(X.PREF),required=True);args=cli.parse_args();b=args.support;path=H/f'Trees-{b}.json';recs=[]
 assert __debug__
 if not args.write:recs=json.loads(path.read_bytes());assert [r[:2] for r in recs]==X.PREF[b]
 for n,(i,j) in enumerate(X.PREF[b]):
  rows=((X.A,i),(X.Y,j));stats={'nodes':0}
  if args.write:
   t=tree(b,rows,args.depth,args.cap,stats);recs.append([i,j,t]);path.write_text(json.dumps(recs,separators=(',',':'))+'\n')
  else:t=recs[n][2];verify(b,rows,t)
  print(b,i,j,'closed' if closed(t) else 'OPEN',stats['nodes'],flush=True)
 print('TOTAL',b,sum(closed(r[2]) for r in recs),'/',len(recs),flush=True)
if __name__=='__main__':main()
