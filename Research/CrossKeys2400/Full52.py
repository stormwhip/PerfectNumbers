"""Strict full-fiber acceptance for (11,16) f52; requires every formerly-open i."""
import argparse,hashlib,json,sys,time
from pathlib import Path
from ast import literal_eval
from subprocess import run,PIPE,STDOUT
from importlib.util import spec_from_file_location,module_from_spec
H=Path(__file__).resolve().parent

def main():
    if not __debug__: raise SystemExit('cannot use -O')
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--repo',required=True,type=Path);p.add_argument('--packet',required=True,type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
    t0=time.monotonic();kernel=H/'Partial52Deep.py'
    r=run([sys.executable,'-I','-S','-B',str(kernel),'--repo',str(a.repo.resolve()),'--packet',str(a.packet.resolve())],stdout=PIPE,stderr=STDOUT,text=True,encoding='utf8',timeout=420)
    assert r.returncode==0,r.stdout[-4000:]
    d=literal_eval(r.stdout.strip()); assert d['key']==[11,16] and d['f']==52 and d['alpha']==1
    assert d['price_packet_sha256']==hashlib.sha256(a.packet.read_bytes()).hexdigest()
    assert d['frozen_v2_sha256']=='f392b4d02bca875bfe0b2b344a76aff0e4ea075b05bac478d5abc15cb3da585d'
    assert set(d['added'])==set(range(12,52)) and set(d['low_floors'])|set(d['high_floors'])==set(range(12,52)), sorted(set(range(12,52))-set(d['added']))
    spec=spec_from_file_location('RepairEulerFull52',H/'RepairEuler.py'); repair=module_from_spec(spec);spec.loader.exec_module(repair)
    all_orders=repair.compute(a.repo,fs=(52,));assert all_orders['records'][52]['alpha1_low_i']==list(range(12))
    proof={i:max(d['low_floors'].get(i,0),d['high_floors'].get(i,0)) for i in range(12,52)}
    assert all(v>=2400 for v in proof.values())
    out=dict(status='VERIFIED_CONDITIONAL_FULL_FIBER',key=[11,16],closed=[52],prior_public_complete=29,known_transferred_other_complete=[16,46,60],combined_complete=33,denominator=47,remaining=[1,2,4,6,8,12,18,22,24,28,30,36,40,42],newly_closed_shards=0,full_key=False,minimum_added_floor=min(proof.values()),all_order_repair=all_orders,full_receipt=d,kernel_sha256=hashlib.sha256(kernel.read_bytes()).hexdigest(),seconds=round(time.monotonic()-t0,3))
    print(out)
    if a.output:
        assert a.output.resolve().parent==H
        a.output.write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':main()
