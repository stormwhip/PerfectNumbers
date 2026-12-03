"""Discovery-only materialization of current anchor-22 candidate registries."""
import json
import re
from Scope import HERE
W=HERE/'Work'
pool=json.loads((W/'HistoricalRegistry.json').read_bytes())
for j in (4,6,10):
    name=f'KGe22x16D{j}'
    fs=[W/f'{name}.{s}' for s in ('splitplus.v22','seed','allow')]
    ids={p for f in fs for p in re.findall(r'[0-9]{20,}',f.read_text())}
    (W/f'ResumeRegistry-{name}.json').write_text(json.dumps({'schema':'V22ECPP1','ecpp':{p:pool[p] for p in ids if p in pool}}),encoding='ascii')
