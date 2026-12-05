"""Under a conditional second axis, pivot to the largest other authenticated demand."""
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent));from R6X2Split import *

def check(e,js):
 r,a,h,g=ready();assert e in a['open'];r[P]=e;s=S+[P,e];q=max(q for d,qs in g.items() if (e+1)%d==0 for q in qs);d=exact_split(r,q,E.split(r,q));assert js in d['spectrum'];r[q]=js;s+=[q,js];D=E.state(r)[2];v=max(j for j in h if j!=q and D%j==0);return node(r,s,v,h)
if __name__=='__main__':print(json.dumps(check(*map(int,sys.argv[1:]))))
