"""Cold h10 P1 exact upper fixed Euler ten price and seven cheap cuts."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H10 import setup,P,C,F,G1,G2
from H10Fixed import fixed
from H22 import abundant


def check(mode):
    assert __debug__;p,a,x,s,y,c=setup();assert s['spectrum']==list(range(2,51,2)) and s['first_unaffordable']==103
    h=(*F,*G1,*G2);a={};b={}
    for j in (14,20,26,32,38,44,50):
        q,_=abundant({**x,C:j},h);assert q>2;a[j]='abundance'
    low=(22,24,28,30,34);high=(36,40,42,46,48)
    want={22:2500,24:2590,28:2736,30:2760,34:2987,36:2989,40:3144,42:3235,46:3386,48:3528}
    ls=low if mode=='low' else high if mode=='high' else (*low,*high)
    for j in ls:
        r=fixed({**x,C:j},h,(P,C));assert r['closed'] and r['floor']==want[j];b[j]=r['floor'];print(json.dumps(dict(scope=[12,10,P,1,C,j],**r)),flush=True)
    return dict(scope=[12,10,P,1],split=s,abundance=sorted(a),bank=b,remaining=sorted(set(s['spectrum'])-set(a)-set(b)),closed=False)

if __name__=='__main__':
    assert len(sys.argv)==2 and sys.argv[1] in ('--low','--high','--check')
    print(json.dumps(check(sys.argv[1][2:]),ensure_ascii=True),flush=True)
