"""Optional discovery of exact joint cells. Run in WSL from repo root."""
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
w = HERE/'Work'
q, r = 3044803, 99995282631947
opts = ['--adaptive','--propagate','--blocks','--cyclo-supply','--joint-cyclo','--lte-supply',
        '--price','--supply','--forest','32','--knapsack','3000','--trial','75000',
        '--nodes','12000','--depth','200','--seconds','10']
for f, js in ((172,[2,4]),(166,[2,4,6,8]),(162,[2,4,6,8]),(156,[2,4,6,8,10,12]),
              (150,list(range(2,15,2))),(148,list(range(2,17,2))),
              (146,list(range(2,17,2))),(140,list(range(2,21,2)))):
    for j in js:
        stem = w/f'P{f}_{j}'
        inp = stem.with_suffix('.seed')
        inp.write_text(f'V22SEED1\nbound 2400\nexact 19 16\nexact {q} {f}\nexact {r} {j}\n',encoding='ascii')
        extra = []
        for suffix, flag in (('hints','--factor-cache'),('allow','--prime-candidates')):
            union = set()
            for z,h in ((q,f),(r,j)):
                p = w/f'Q{z}f{h}.{suffix}'
                if p.exists(): union.update(p.read_text().splitlines())
            if union:
                dst=stem.with_suffix('.'+suffix)
                dst.write_text(''.join(x+'\n' for x in sorted(union,key=int)),encoding='ascii')
                extra += [flag,str(dst)]
        with stem.with_suffix('.log').open('wb') as out:
            x = subprocess.run(['.v22-local/ProofTreeV22',str(inp),str(stem.with_suffix('.v22')),*opts,*extra],stdout=out,stderr=out)
        print(f,j,x.returncode,flush=True)
