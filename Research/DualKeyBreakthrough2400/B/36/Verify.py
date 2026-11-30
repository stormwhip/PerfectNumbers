"""Pass --full to reproduce every accepted hard terminal subcertificate (read-only)."""
from pathlib import Path
import sys,json,subprocess
H=Path(__file__).resolve().parent

def invoke(name,*args):
    subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(H/name),*map(str,args)],check=True)

def main(full):
    if full:
        invoke('Tariff.py',11);invoke('Branch2.py',150,8);invoke('High156.py');invoke('Joint156.py');invoke('Role156.py');invoke('Internal156.py');invoke('Role156.py','--outer')
        for h,f,j in ((150,8,45),(256,11,80)):
            invoke('Premium36.py',h,18,1000001);invoke('Inner150.py',h,j);invoke('LinearFast.py',h,f,'--premium');
            if h==256:invoke('SmallEuler.py')
            invoke('LocalBlocks.py',h,f,j,'--tax')
        for h in (102,108):
            invoke('EulerHead.py',h,305);invoke('EulerSmallPrice.py',h);invoke('TargetPrime.py',h)
    if '--late' in sys.argv:
        invoke('Inner150.py',150,39);invoke('SetDifference.py');invoke('Tariff.py',6);invoke('LinearFast.py',256,6,'--premium');invoke('LocalBlocks.py',256,6,80,'--tax')
        for h in (102,108):invoke('HighTwo.py',h);invoke('HighJoint.py',h);invoke('BindHeights.py',h);invoke('LateHeights.py',h)
    cnt={}
    for h,f,j in ((150,8,45),(256,6,80)):
        z=json.loads((H/f'Local-{h}-{f}-{j}-Tax.json').read_bytes());labs={(int(s),i,d) for s,rows in z.items() for i,d in rows};assert len(labs)==sum(map(len,z.values()));mn=min(map(int,z));mx=max(map(int,z));cnt[str(h)]={'true_cells':len(labs),'depths':len(z),'min':mn,'max':mx}
    z=json.loads((H/'Outer156.json').read_bytes());assert len(set(map(tuple,z)))==len(z)==2450 and min(j for i,j in z)==20;cnt['156/46']={'all_external_linear':len(z)};assert (cnt['150']['true_cells'],cnt['256']['true_cells'])==(804,1207);print('five frozen prefixes: 102,108,150,156/46,256; reduced not closed',json.dumps(cnt),flush=True)
if __name__=='__main__':assert __debug__;main('--full' in sys.argv)
