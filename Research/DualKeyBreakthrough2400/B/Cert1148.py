"""Import optional GP output for hints; replay uses only deterministic integer verification."""
import json,sys,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Leaves1148 import *

def run(f,h,gen=False):
    x=json.loads((HERE/f'Grow-{f}-{h}.json').read_bytes());extra=x['edges'];r=K[f];P=[(11,48),(T,f),(r,h)];small={4:(5,41),6:(5279,16633,25229,1427329)} if f==4 else {};_,_,(s,roots,edges,_)=leaf(f,h,extra=small.get(h,()));chainpath=HERE/f'Ecpp-{f}-{h}.json';large=sorted({y for y,z in extra if y>=2**64});book=bank()['ecpp'].copy()
    if gen:
        want=[y for y in large if str(y) not in book];cmd='default(parisizemax,1000000000);\n'+''.join(f'print(primecert({y}));\n' for y in want);gp='Research/DualKeyBreakthrough2400/B/Tools/usr/bin/gp';r0=subprocess.run(['wsl','--exec',gp,'-fq'],input=cmd,capture_output=True,text=True,check=True);cert=[json.loads(line) for line in r0.stdout.splitlines() if line.startswith('[[')];assert len(cert)==len(want),(r0.stderr,len(cert),len(want));chainpath.write_text(json.dumps({str(rows[0][0]):rows for rows in cert},separators=(',',':'))+'\n',encoding='utf8')
    book.update(json.loads(chainpath.read_bytes()));ck=Recheck(book,{});pr=cache(lambda y:pock(y) if y in P4 else ck.prime(y));C.validate_forest(s,roots,edges+extra,96,pr);v=C.Forest(s,roots,edges+extra,96).lower()[0];w=exact_absence_bound(P,roots,edges+extra,96,s.bad,B);assert min(v,w)>B;print('CERTIFIED f,h',f,h,'edges',len(edges+extra),'dual floors',len(str(v))-1,len(str(w))-1,flush=True)
if __name__=='__main__':assert __debug__;sys.set_int_max_str_digits(0);run(int(sys.argv[1]),int(sys.argv[2]),'--generate' in sys.argv)
