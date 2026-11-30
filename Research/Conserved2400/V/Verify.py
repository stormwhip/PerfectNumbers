"""One-button independent receipt. Defaults to quick+primary frozen claims; --full adds heavy complete enumerations. No writes/network, stdlib only."""
import argparse,subprocess,sys,json
from pathlib import Path
H=Path(__file__).resolve().parent

def run(f,*args,snapshot=None):
    print('RUN',f,*args,flush=True)
    cmd=[sys.executable,'-B','-X','int_max_str_digits=0',str(H/f),*map(str,args)]
    if snapshot:assert json.loads(subprocess.check_output(cmd))==json.loads((H/snapshot).read_bytes())
    else:subprocess.run(cmd,check=True)

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--full',action='store_true');args=a.parse_args()
    run('Baseline.py',snapshot='Baseline.json');run('SevenDomain.py',snapshot='SevenDomain.json')
    for cmd in [('FifthCheck.py',),('LinearCheck.py',),('LinearCheck.py','out',115,3),('LinearCheck.py','out',32),('MassCheck.py',),('OrderedCheck.py',),('SmallCheck.py',),('ZeroCheck.py',),('ColorCheck.py',),('EmitterCheck.py',),('NormPrime.py',),('ForestCheck.py','axis',2,5,9,12,13,14,16,18,20),('GridCheck.py','--layer','82,2'),('NetworkCheck.py',5000003)]:run(*cmd)
    if args.full:
        for cmd in [('NetworkCheck.py',5000003,'--tier'),('RefundCheck.py',5000003,'--tier'),('GridCheck.py','--layer-ledger'),('GridCheck.py','--plus-ledger'),('GridCheck.py','--quota'),('GridCheck.py','--split'),('Last19.py',),('SingleCheck.py',),('EndpointAudit.py',)]:run(*cmd)
    print('PASS V lanes selected; other/exploratory cases not implied',flush=True)
if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    main()
