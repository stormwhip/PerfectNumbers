"""Discovery: feed proposed ECM factors of the current worst forest witness."""
import json
from math import log10
from pathlib import Path
import sys
from sympy import isprime

H = Path(__file__).resolve().parent
R = H.parents[1]
W = H.parent/'Small'/'Work'
S = H.parents[2]/'.v22-local'/'p19-screen'
sys.path.insert(0,str(R/'Nov25/Compose'))
import Compose as C
Q = 109912203092239643840221


def main(t, promote):
    pth = W/f'{t}.grow.json'
    d = json.loads(pth.read_bytes())
    st = C.State([(19,18),(Q,t)], absent=d['bad'])
    f = C.Forest(st,d['roots'],d['edges'],d['head'],record=True)
    low,z = f.lower()
    print('working log floor',log10(low),flush=True)
    owners = dict(d['edges'])
    for p,e,rr in f.witness(z):
        if rr < 10**10:
            continue
        tag = f'phi{p}-{e}'
        if not promote:
            (S/(tag+'.ecm')).write_text(str(rr)+'\n',encoding='ascii')
            print(tag,len(str(rr)),flush=True)
            continue
        for result in (S/(tag+'.ecm.result'),S/(f'phi{p}.ecm.result')):
            if not result.exists():
                continue
            for q in sorted(map(int,result.read_text().split())):
                if q>2 and rr%q==0 and st.D%q and q not in f.V and q not in owners and q not in st.rows and q not in st.bad and isprime(q):
                    owners[q]=p
                    print('growth hint', q, 'divides sigma from', p, e, flush=True)
    if promote:
        d['edges'] = sorted(owners.items())
        assert owners != dict(f.owners), 'No new candidate edges'
        # This scratch growth engine only accepts subsequently proven labels.
        # Stage candidate prime certificates through its prime() before use.
        sys.argv = ['grow.py',str(t),str(d['head'])]
        text = (W/'grow.py').read_text(encoding='utf8').rsplit('main()',1)[0]
        env={'__name__':'_cert','__file__':str(W/'grow.py')}
        exec(compile(text,str(W/'grow.py'),'exec'),env)
        d['edges'] = [(q,p) for q,p in d['edges'] if q in f.V or env['prime'](q)]
        d['ec'],d['pock'] = env['ec'],env['pk']
        pth.write_text(json.dumps(d,separators=(',',':'))+'\n', encoding='ascii')


if __name__=='__main__':
    main(int(sys.argv[1]),'--promote' in sys.argv)
