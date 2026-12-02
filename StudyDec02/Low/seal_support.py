"""Assemble explicit support checkpoints. Unconditionality is decided by Support.py."""
import argparse,gzip,json,subprocess,sys
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parents[1];sys.set_int_max_str_digits(0)
p=argparse.ArgumentParser();p.add_argument('--gp',required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('inputs',nargs='+',type=Path);a=p.parse_args();branches=[];ss=set();book={}
for path in a.inputs:
    obj=json.loads(path.read_bytes());rows=obj['rows'];f=rows[1][1];c=obj['cert'];ab=obj.get('absent',([3] if f==1 else []));branches.append([f,ab,rows,c]);ss.update(q for q,k in rows);ss.update(c['roots']);ss.update(u for u,v in c['owners']);
    if len(rows)==4:ss.add(24971188701246393499693)
for path in list((R/'Research/CrossKeys2400').glob('*.json.gz'))+list(H.glob('*.json.gz')):
    b=json.load(gzip.open(path)).get('ecpp',{});book.update({str(p):b[str(p)] for p in ss if str(p) in b})
for z in sorted(ss):
    if z<2**64 or str(z) in book:continue
    v=subprocess.run([a.gp,'-fq'],input=f'default(parisizemax,1500000000)\nprint(primecert({z}))\n',capture_output=True,text=True,check=True);book[str(z)]=json.loads(v.stdout.strip());assert book[str(z)]
a.out.write_bytes(gzip.compress(json.dumps(dict(branches=branches,ecpp=book)).encode(),mtime=0))
