"""Single read-only entry point. Default = incidence and joins, not a full arithmetic replay.
--full replays all NEW arithmetic of both registered keys; --cold also replays their declared old dependencies.
--independent selects independent V verifiers. Conditional-key packs have their own receipt levels.
"""
import argparse,subprocess,sys
from pathlib import Path
H=Path(__file__).resolve().parent

def call(path,*args):
    print('RUN',path,*args,flush=True)
    argv=[str(H/path),*args]
    # -I removes the script directory too. Explicitly allow only this local checker directory.
    bootstrap='import runpy,sys;from pathlib import Path;sys.argv=sys.argv[1:];sys.path.insert(0,str(Path(sys.argv[0]).parent));runpy.run_path(sys.argv[0],run_name="__main__")'
    subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0','-c',bootstrap,*argv],check=True)

def main():
    assert __debug__;p=argparse.ArgumentParser(description=__doc__);p.add_argument('--full',action='store_true');p.add_argument('--cold',action='store_true');p.add_argument('--independent',action='store_true');p.add_argument('--conditional',action='store_true');args=p.parse_args()
    call('Projection.py');call('V/Project.py','--current','7:486','7:906')
    if args.full or args.cold:
        call('A/Full.py',*(['--historical'] if args.cold else []));call('C/CompleteKey.py',*(['--cold'] if args.cold else []))
    else:call('C/CompleteKey.py','--join')
    if args.independent:call('V/Verify.py','--full');call('V/Key906.py');call('V/Key486.py')
    if args.conditional:call('B/Tier.py');call('B/Partition.py');call('B/EndpointSeal.py');call('B/OuterSeal.py');call('D/Verify.py');call('E/Delivery.py')
    print('PASS selected evidence lanes only',flush=True)
if __name__=='__main__':main()
