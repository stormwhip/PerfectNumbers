"""Re-root every conditional leaf; fully factor small residuals only as discovery."""
import sys,json,gzip,urllib.request,concurrent.futures,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Leaves1148 import *
import sympy as sp

def lookup(args):
    f,h=args;r=K[f];u=C.sig_odd(r,h);ds=sp.factorint(u,limit=2000);res={int(y) for y in ds if sp.isprime(y)}
    try:res|={int(y) for y,e in json.load(urllib.request.urlopen('https://factordb.com/api?query='+str(u),timeout=8))['factors'] if sp.isprime(int(y))}
    except Exception:pass
    return sorted(res)
if __name__=='__main__':
    data=json.loads((HERE/'Heads1148.json').read_bytes());targets=[(f,h) for f in (12,16) for h in data[str(f)]['remain']];pool=concurrent.futures.ThreadPoolExecutor(8);vals=dict(zip(targets,pool.map(lookup,targets)));out={f'{f},{h}':v for (f,h),v in vals.items()};(HERE/'LeafRoots.json').write_text(json.dumps(out,separators=(',',':'))+'\n',encoding='utf8');print({k:len(v) for k,v in out.items()},flush=True)
