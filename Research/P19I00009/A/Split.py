"""Produce exact forced-prime child seeds; no discovered domain is accepted on trust."""
import json
import sys
import runpy
from Scope import HERE, V, cases
REPLAY = runpy.run_path(str(HERE/'Replay.py'))
local_seed, registries = (REPLAY[k] for k in ('local_seed', 'registries'))

W = HERE/'Work'
SPLITS = {'KGe16x16I36': 507937,
          'KGe16x16I40': 5830315664704917692891808685958383803911120941012580166269121276198468733,
          'KGe16x16I46': 174079991239209595272528083823426479263271712390458087394685989438884851872798143,
          'KGe16x16I48': 152451808700493611,
          'KGe16x16I10': 2346320474383711003267,
          'KGe16x18I10': 2346320474383711003267,
          'KGe22x16': 7550870927, 'KGe22x10': 398959160491,
          'KGe2x10': 182112525667939520774413563504779018430819742067,
          'KGe2x12': 9117725871317006017050219141153446886792265763004580898521}


def children(name,s,reg):
    b,st = V._seed(local_seed(s),reg)
    z = SPLITS[name]
    assert reg(z) and V._arithmetic(st).d%z==0
    for child in V._split(st,V._arithmetic(st),z,b):
        a=V._arithmetic(child)
        if a.conflict or a.x*a.d>b or a.sigma>2*a.x:
            continue
        f=dict(child.exact)[z]
        ss=local_seed(s)+f'exact {z} {f}\n'
        assert V._seed(ss,reg)[1]==child
        yield f'{name}D{f}', ss


if __name__=='__main__':
    pool = json.loads((W/'HistoricalRegistry.json').read_bytes())
    reg, _ = registries(pool)
    wanted = set(sys.argv[1:]) or set(SPLITS)
    for name,s,_ in cases():
        if name not in wanted:continue
        names=[]
        for child,ss in children(name,s,reg):
            (W/f'{child}.seed').write_text(ss,encoding='ascii',newline='\n')
            for suffix in ('hints','allow'):
                f=W/f'{name}.{suffix}'; text=f.read_text() if f.exists() else ''
                p=SPLITS[name]
                if suffix=='allow' and p>=2**64 and str(p) not in text.splitlines():text+=f'{p}\n'
                (W/f'{child}.{suffix}').write_text(text,encoding='ascii',newline='\n')
            names.append(child)
        print(name, SPLITS[name], names,flush=True)
