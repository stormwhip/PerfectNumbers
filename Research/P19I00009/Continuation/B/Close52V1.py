"""Complete h52 primary Euler height 1 via exact second and third owner covers."""
from argparse import ArgumentParser
from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from H52Euler import P,setup,run,run3,FACT,SPECTRA


def verify():
    assert __debug__
    _,_,q,es=setup(1,2);assert q==28476955709 and es==list(range(2,43,2))
    for b in es:
        if b in FACT:continue
        z=run(1,b,'latest' if b in (8,10,12,16,18) else 'pair')
        assert z['closed'] and z['scope']==[12,52,P,1,q,b]
        print(json.dumps(z,sort_keys=True),flush=True)
    for b,cs in SPECTRA.items():
        w=FACT[b][-1]
        for c in cs:
            mode='secondary' if (b,c)==(6,2) else 'tightboth' if b==2 and c in (4,6,10) else 'pair'
            z=run3(b,c,mode);assert z['closed'] and z['scope']==[12,52,P,1,q,b,w,c]
            if mode!='pair':assert z['why']=='fixed_euler' and z['floor']=={(6,2):2486,(2,4):2437,(2,6):2486,(2,10):2693}[b,c]
            print(json.dumps(z,sort_keys=True),flush=True)
    return dict(scope=[12,52,P,1],closed=True,secondary_owner=q,secondary_exhausted=es,
                tertiary={b:[FACT[b][-1],cs] for b,cs in SPECTRA.items()},whole_closed=False,
                primary_remaining=[2,4,10],prior_required='Close52V6.py --check')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true',required=True);p.parse_args()
    print(json.dumps(verify(),sort_keys=True),flush=True)
