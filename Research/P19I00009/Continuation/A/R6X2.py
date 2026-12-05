"""Cold x2 high-axis cuts with authenticated cyclotomic factors and real 5,7 bans."""
import json,sys,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE));from R6Lower import try_leaf
from R6Height28 import exact_split,E,O,R,registry
P=9163816273; J=719850697; S=[2,6,2,J,2]
from math import prod,gcd
from functools import cache
BASIC=(181,499,15901,38167,38239,418699,18848953,P,111753857,577,2473,22669,865364749,337,743,20399,1437193,342730481,27130261,99149,110578114879,87931,3108768225181,738737891,6359,119813,473939,6417599)

def setup():
 z=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B',str(HERE/'H6Parent.py'),'2','2']));assert z['scope']==S and z['bans']==[5,7];r=dict(z['rows']);assert R.C.sigma(J,2)==3*18848953*P
 ref='833c425dfa1691c4cd1d1feb01ad6a01c9b0c41a:Research/P19I00009/LocalFrontier.json';assert subprocess.check_output(['git','-C',str(HERE),'rev-parse',ref]).strip()==b'22f0b5f55577fa80ca9c9edff431c8649aa84c73';f=json.loads(subprocess.check_output(['git','-C',str(HERE),'cat-file','blob',ref]));a,=f['refined_cells']['2,6']['nested']['scopes']['2,719850697,2']['partitions'];reg=registry(());O.owner_registry=lambda:reg;assert all(reg(q) for q in BASIC);d=exact_split(r,P,a['live']);assert a['scope']==S and a['owner']==P and d['first_unaffordable']==a['tail']==132 and len(a['open'])==40;return r,a

def leaf(w,t,hs):
 p,e=t[-2:];sig=R.C.sigma(p,e)
 if gcd(sig,35)>1:return dict(scope=t,closed=True,why='forbidden_output',factor=gcd(sig,35))
 return try_leaf(w,t,hs)
if __name__=='__main__':
 r,a=setup()
 for e in map(int,sys.argv[1:]):
  assert e in a['open'];print(json.dumps(leaf({**r,P:e},S+[P,e],BASIC)),flush=True)
