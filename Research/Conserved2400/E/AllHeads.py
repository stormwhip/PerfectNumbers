"""Rank and certify entire secondary assignments across six genuinely unfinished first heads."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from Mask import *
import Cross
from math import prod
from fractions import Fraction
from Leaf import sig

def over(pk):
 s=C.State(pk);known={p for p in set(FACT[pk[1][1]]+ROOT+SMALL) if p not in s.rows and not s.D%p};a=Fraction(prod(sig(p,e) for p,e in pk),s.X)
 for p in known:a*=Fraction(sig(p,2),p*p)
 return min([a]+[a*Fraction(p*(p+1),sig(p,2)) for p in known if not s.fixed_euler and p%4==1])>2

def calc(f,k,pk,donor=52,hd=96):
 if over(pk):return 'abundance'
 d=[r['tree'] for r in old['records'] if r['f']==donor][0];Cross.tr=d;s=C.State(pk,absent=mask(pk));assert not s.conflict and s.bad[0]==19;r,e=Cross.graph(s);r=sorted(set(r)|{p for p in FACT[f]+ROOT+SMALL if p not in s.rows and not s.D%p});e=[(p,z) for p,z in e if p not in r];C.validate_forest(s,r,e,hd,check);a=C.Forest(s,r,e,hd).lower()[0];b=exact_absence_bound(pk,r,e,hd,s.bad,B) if a>B else a;return len(str(min(a,b)))-1 if min(a,b)>B else None
if __name__=='__main__':
 assert __debug__;f=int(sys.argv[1]);known={1:[110,112,114,116,118,120,122,124],4:[33,37,38,21,24,25,28,29,30,32,34,36],6:[32,20,22,24,26,28,30],16:[65,69,74,76,77,84,90,92,94,97,98,101,104,105,106],22:[54,65,69,74,76,77,84,86,90,92,93,94,97,98,100],24:[54,65,69,74,76,77,84,86,90,92,93,94,97,98]}
 opts,tail=child_domain([(7,34),(T,f)],(19,),Q[f]);ks=sorted(set(map(int,opts))-set(known[f]),reverse=True);assert len(ks)=={1:51,4:14,6:9,16:62,22:57,24:57}[f]
 for k in ks:print('RESULT',f,k,calc(f,k,opts[str(k)]),flush=True)
