from pathlib import Path
import sys, json
sys.path.insert(0,str(Path(__file__).resolve().parent));from Grid import *
from Cells import min_multiplier

def splitrough(n):
 rows,T=state_rows()[n];st=C.State(rows);rs,ed=graph(st,VS,ES,T);C.validate_forest(st,rs,ed,12,prime);u=min_multiplier(st,E.basic(),rs,ed,12,T);Q=min([2*T*p**a*t**b-1 for a,b in u] or [B+1]);fixed=prod(st.rows);pool=fixed*prod(set(rs)|{a for a,b in ed});kids=defaultdict(list)
 for a,b in ed:kids[b].append(a)
 @cache
 def node(z,h):
  f=h+(h%2);best=B+1
  for _ in range(20):
   if z**f>=best:break
   y=sig(z,f);a,b,ok=vm(z,f)
   if ok:
    extra=prod(w for d,v in blocks(z,f) if (w:=strip_block(v,pool))<Q);cost=z**f*extra*prod(node(j,V(y,j)) for j in kids[z] if y%j==0);best=min(best,cost)
   f+=2
  return min(best,z**f)
 free=Q*st.X*prod(node(z,V(st.D,z)) for z in rs)*prod(w for z,f in rows for d,v in blocks(z,f) if (w:=strip_block(v,pool))<Q or z==s)
 return free,Q
@cache
def strip_block(v,pool):
 while (g:=gcd(v,pool))>1:v//=g
 return v
if __name__=='__main__':
 sys.set_int_max_str_digits(0);arr=[]
 for n in state_rows():
  a,q=splitrough(n);arr.append([len(str(a))-1,n,len(str(q))-1]);
 arr.sort(reverse=True);print(arr[:30]);(H/'SimpleRank.json').write_text(json.dumps(arr))
