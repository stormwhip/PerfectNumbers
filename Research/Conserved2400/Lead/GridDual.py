"""Recheck nonreserved column cuts after an actual exact exponent branch. Discovery stores only witnesses that strictly clear their branch."""
from pathlib import Path
import sys,json
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parent/'C/Phase2'));import DualOptimize as D
from Indiv import C,B,V,graphmode,state_rows,graph
Z=503520251634863227

def cand(extra,mode,mask):
    rr,T=state_rows()['2,2'];s=C.State(rr+list(extra));vs,es,ck=graphmode(mode);rt,_=graph(s,vs,es,T);return sorted(rt,reverse=True)

def test(extra,mode,mask,warm,search=False):
    m=D.Model('2,2',mode,mask,tuple(extra),head=40);w={int(z):v for z,v in warm.items() if int(z) in m.labels};v,_=m.solve(w)
    if v<=B**8 and search:
        v2,w2=m.optimize(rounds=14)
        if v2>v:v,w=v2,w2
    return v,w

def stage(mode='mask14'):
    H0=H.parent/'C/Phase2';warm=json.loads((H0/'Opt_mask11_2x2.json').read_bytes())['2,2'][1];r={}
    for f in (2,10,16,18,28):
        r[str(f)]={};extra=[(Z,f)]
        for mask in (1,5,9):
            v,w=test(extra,mode,mask,warm,True);r[str(f)][str(mask)]=[min(2401,(len(str(v))-1)//8),w,v>B**8];print(f,mask,(len(str(v))-1)//8,v>B**8,flush=True)
        (H/'GridDualLedger.json').write_text(json.dumps(r))
if __name__=='__main__':sys.set_int_max_str_digits(0);stage(sys.argv[1] if len(sys.argv)>1 else 'mask14')
