"""Deduplicate the no-three forest axis across k; dispatch all trust to AxisReplay.py."""
import argparse,gzip,json,subprocess
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parents[1]
p=argparse.ArgumentParser();p.add_argument('--gp',required=True);p.add_argument('--cells',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--improved',type=Path,required=True);a=p.parse_args();cases={};book={};edges=[];ids={};ss=set()
for path in sorted(a.cells.glob('cell*.json')):
    k=int(path.stem[4:]);better=a.improved/str(k)/'best1.json';ds=[json.loads(p.read_bytes()) for p in (path,better) if p.exists()];d=max(ds,key=lambda d:d['cert']['floor']);c=d['cert'];assert d['rows']==[[11,18],[6115909044841454629,1],[278218153,k]] and d['absent']==[3]
    if c['floor']<2400:continue
    ix=[]
    for z,y in c['owners']:
        if (z,y) not in ids:ids[z,y]=len(edges);edges.append([z,y])
        ix.append(ids[z,y]);ss.add(z)
    ss.update(c['roots']);cases[str(k)]=[c['head'],c['floor'],c['roots'],ix]
for path in list((R/'Research/CrossKeys2400').glob('*.json.gz'))+list(H.glob('*.json.gz')):
    b=json.load(gzip.open(path)).get('ecpp',{});book.update({str(p):b[str(p)] for p in ss if str(p) in b})
for z in sorted(ss):
    if z<2**64 or str(z) in book:continue
    v=subprocess.run([a.gp,'-fq'],input=f'default(parisizemax,1500000000)\nprint(primecert({z}))\n',capture_output=True,text=True,check=True);book[str(z)]=json.loads(v.stdout.strip());assert book[str(z)]
a.out.write_bytes(gzip.compress(json.dumps(dict(cases=cases,edges=edges,ecpp=book)).encode(),mtime=0))
