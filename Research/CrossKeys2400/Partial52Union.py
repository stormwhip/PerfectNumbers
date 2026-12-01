"""Cold-run both disjoint-price kernels, bind bytes, and print the exact union (partial only)."""
import argparse,hashlib,json,sys,time
from pathlib import Path
from subprocess import run,PIPE,STDOUT
from ast import literal_eval
H=Path(__file__).resolve().parent

def main():
    if not __debug__: raise SystemExit('cannot use -O')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',required=True,type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    st=time.monotonic(); results={}
    for name in ('Partial52.py','Partial52Deep.py'):
        path=H/name
        r=run([sys.executable,'-I','-S','-B',str(path),'--repo',str(a.repo.resolve())],stdout=PIPE,stderr=STDOUT,text=True,encoding='utf8',timeout=320)
        assert r.returncode==0,r.stdout[-3000:]
        cert=literal_eval(r.stdout.strip());assert cert['status']=='VERIFIED_CONDITIONAL_PARTIAL' and cert['key']==[11,16] and cert['f']==52 and cert['alpha']==1 and not cert['new_complete_fibers']
        results[name]=dict(script_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),result=cert)
    joined=set().union(*(x['result']['added'] for x in results.values())); assert joined==set(range(12,20))|set(range(36,52))
    assert len({x['result']['frozen_v2_sha256'] for x in results.values()})==1
    out=dict(status='VERIFIED_CONDITIONAL_PARTIAL',key=[11,16],f=52,alpha=1,frozen_closed=list(range(12)),new_excluded=sorted(joined),remaining=sorted(set(range(12,52))-joined),new_complete_fibers=[],results=results,seconds=round(time.monotonic()-st,3))
    print(out)
    if a.output:
        assert a.output.resolve().parent==H
        a.output.write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':main()
