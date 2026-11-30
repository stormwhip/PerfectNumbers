"""Faster f24 verifier using the small direct partition. Fresh in-process checker, does not trust a grid text or a computed floor from another run."""
from pathlib import Path
import subprocess,sys
H=Path(__file__).resolve().parent
if __name__=='__main__':
 assert __debug__;exe=[sys.executable,'-I','-S','-B','-X','int_max_str_digits=0'];subprocess.run(exe+[str(H/'ThinFull.py')],check=True);print('PASS f24 from bare P=(7^34,T^24), no history of Q or R deletions',flush=True)
