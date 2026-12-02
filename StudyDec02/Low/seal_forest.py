"""Seal positive whole or second-axis discovery snapshots for the frozen verifier."""
import argparse,gzip,json,subprocess,sys
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parents[1];sys.path.insert(0,str(R/'Research/CrossKeys2400'));import Verify as V
sys.set_int_max_str_digits(0)
p=argparse.ArgumentParser();p.add_argument('--gp',required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('inputs',nargs='+',type=Path);a=p.parse_args();claims={};ss=set();book={};key=(11,18);t=V.PIVOTS[key]
for path in a.inputs:
    doc=json.loads(path.read_bytes());rs=doc['rows'];assert rs[0]==list(key) and rs[1][0]==t;f=rs[1][1];c=doc['cert'];assert c['method']=='forest' and c['floor']>=2400; ss.update(c['roots']);ss.update(u for u,v in c['owners']);ss.update(u for u,v in rs)
    if len(rs)==2:
        assert str(f) not in claims;claims[str(f)]=c
    else:
        assert len(rs)==3;z,k=rs[2];ds,ta=V.children([key,(t,f)],z);node=claims.setdefault(str(f),dict(method='partial_split',pivot=z,domain=ds,cases={},tail=ta));assert node['pivot']==z and k in ds and str(k) not in node['cases'];node['cases'][str(k)]=c
for pth in (R/'Research/CrossKeys2400').glob('*.json.gz'):
    b=json.load(gzip.open(pth)).get('ecpp',{});book.update({str(p):b[str(p)] for p in ss if str(p) in b})
for z in sorted(ss):
    if z<2**64 or str(z) in book:continue
    v=subprocess.run([a.gp,'-fq'],input=f'default(parisizemax,1500000000)\nprint(primecert({z}))\n',capture_output=True,text=True,check=True);book[str(z)]=json.loads(v.stdout.strip());assert book[str(z)]
a.out.write_bytes(gzip.compress(json.dumps(dict(key=key,claims=claims,ecpp=book)).encode(),mtime=0))
