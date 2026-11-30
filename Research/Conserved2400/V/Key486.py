"""Read-only end-to-end relative checker for (7,486): true domain, tails, old rates, PR19 six, all new certificates; not a discovery generator.
Historical 1517→544 and all 538 new cases are recalculated. --independent additionally recomputes all 189 first-phase2 cells using V prices.
"""
from pathlib import Path
import sys,subprocess,json
H=Path(__file__).resolve().parent;C=H.parent/'C';R=H.parents[1];P=R/'UnifiedEvening2400/TwoPivots';G=R/'JointFrontier2400/Agents/B';P2=C/'Phase2'

def run(script,*args):
    print('RUN',script,*args,flush=True);subprocess.run([sys.executable,'-B','-X','int_max_str_digits=0',str(script),*map(str,args)],check=True)
def direct(directory,code):
    c=f'import sys;sys.path.insert(0,{str(directory)!r});'+code;subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0','-c',c],check=True)
def main():
    run(H/'Original486.py');direct(P,'from VerifyAll import run1;assert run1(7)==(7,544,1517)');run(G/'Seal.py');run(H/'GridCheck.py','--layer-ledger');run(H/'GridCheck.py','--plus-ledger');run(H/'GridCheck.py','--quota');run(H/'GridCheck.py','--split')
    run(P2/'Delta.py','--file','Delta6.json');direct(P2,"from TwoPairs import checkpair;print(checkpair('2,8'),checkpair('8,2'))");run(H/'FinalPair.py',2,2,23,64)
    direct(P2,"from LastCell import complete230;d=complete230();assert len(d)==16");
    for mask in [1,5,9]:run(H/'LastMask.py',mask)
    d=json.loads((P2/'Delta6.json').read_bytes());assert set(d['left'])=={'2,2','2,30','2,8','8,2'} and len(d['closed'])==398
    if '--independent' in sys.argv:run(H/'GridCheck.py','--phase2')
    print('PASS 1517−905−68−6−136−398−4=0, both infinite exponent tails verified',flush=True)
if __name__=='__main__':
    assert __debug__;main()
