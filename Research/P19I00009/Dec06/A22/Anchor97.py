"""Try closing the eighteen surviving exact 97-axis descendants."""
import argparse,json,sys
from pathlib import Path
from functools import cache
from math import prod
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from AnchorDelta import assess,H,R,E,O,ROOT,SCOPE,exact_split,verify_prime
from AnchorFinal import TASKS

FACTORS={2:(3169,),6:(43,967,20241187),8:(1153,3169,240813217),10:(89,837197335075000483),12:(53,79,20359,8224356155341457),16:(62065212901958868055012327674641,),18:(21433,280314943,97199158345481611029493),20:(43,967,3169,11299,20241187,1462536223,41554125397),22:(47,10021699),26:(109,1153,3169,240813217,94336327,18735466069698085279332883),28:(243311,),30:(5234599,894227,86560814174154135219046318815578701530065478419),32:(89,3169,17491),36:(337507116686293990049793563249167463387817822419468016366663340756115941,),38:(53,79,3169,20359,15601),40:(2707,2789),42:(297873401717,943803569044693240741742722138484804807832469632719164836978873986379071),46:(1129,)}

def work(selected,sub,extra=False):
    _,_,fixed=H.K.setup(); reg=O.owner_registry()
    book=json.loads((HERE/'A22LowPock.json').read_bytes())
    add={}
    if extra:
        book.update(json.loads((HERE/'A22LowExtraPock.json').read_bytes()))
        book.update(json.loads((HERE/'A22LowThirtyPock.json').read_bytes()))
        add=json.loads((HERE/'A22LowExtra.json').read_bytes())
    @cache
    def ck(q):return verify_prime(q,book,reg) if str(q) in book else reg(q)
    O.owner_registry=lambda:ck
    zz=json.loads(H.K.subprocess.check_output([sys.executable,'-I','-S','-B',str(H.HERE/'H6Parent.py'),'22','2']))
    assert zz['scope']==SCOPE and R.C.sigma(61,2)==3*13*97
    root=SCOPE+[ROOT,2,97];rs={**dict(zz['rows']),61:2};out=[]
    for e in selected:
        sr=root+[e];r={**rs,97:e};f=FACTORS[e]+tuple(add.get(str(e),()));assert R.C.sigma(97,e)%prod(f)==0
        fs=tuple(q for q in f if ck(q));hints=(*fixed,*fs,37,61,97,13,3)
        z=assess(r,sr,hints)
        p=max(fs,default=1)
        if sub and not z['closed'] and p>3000 and R.C.valuation(E.state(r)[2],p)==1:
            ax=exact_split(r,p,E.split(r,p)); ls=[assess({**r,p:i},sr+[p,i],hints) for i in ax['spectrum']]
            z=dict(scope=sr,closed=all(w['closed'] for w in ls),split=ax,leaves=ls,remaining=[v['scope'] for v in ls if not v['closed']])
        out.append(z);print(e,z['closed'],z.get('why'),[v[-1] for v in z.get('remaining',[])],file=sys.stderr,flush=True)
    return dict(scope=SCOPE+[ROOT,2],selected=selected,results=out)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('heights',type=int,nargs='*');p.add_argument('--sub',action='store_true');p.add_argument('--extra',action='store_true');a=p.parse_args();assert __debug__; print(json.dumps(work(a.heights or sorted(FACTORS),a.sub,a.extra),sort_keys=True))
