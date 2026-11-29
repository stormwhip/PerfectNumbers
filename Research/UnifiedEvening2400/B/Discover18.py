"""Optional discovery only: packaged PARI GP 2.17.3 in Discovery/usr/bin/gp via WSL."""
from First18 import H,inputs
import json,subprocess

def certify(ps):
    cmd='default(parisizemax, 1000000000);\n'+''.join(f'print(primecert({p}));\n' for p in ps)
    path=(H/'Discovery/usr/bin/gp').relative_to(H.parents[2]).as_posix()
    out=subprocess.run(['wsl','--exec', './'+path,'-fq'],input=cmd,capture_output=True,text=True,check=True,cwd=H.parents[2]); print(out.stderr,flush=True)
    rr=[json.loads(line) for line in out.stdout.splitlines() if line.startswith('[[')]; assert len(rr)==len(ps)
    return {str(rows[0][0]):rows for rows in rr}
if __name__=='__main__':
    old,tr=inputs(); need=(set(tr['roots'])|{q for q,p in tr['owners']})-set(map(int,old['ecpp']))-set(map(int,old['pocklington'])); need=sorted(q for q in need if q>=2**64)
    print('Authenticating',len(need),[len(str(q)) for q in need],flush=True); extra=certify(need); (H/'ExtraChains.json').write_text(json.dumps(extra,separators=(',',':'))+'\n')
