"""Isolated-process cold replay of the 7^486 chain from canonical size and emitted s,q identity through historical 1517->612->544->538."""
from pathlib import Path
import sys,json,subprocess
H=Path(__file__).resolve().parent;R=H.parents[1];T=R/'UnifiedEvening2400/TwoPivots';sys.path.insert(0,str(T));import VerifyAll as VA
if __name__=='__main__':
 assert __debug__;sys.set_int_max_str_digits(0);assert VA.run1(7)==(7,544,1517);print('PASS historical 1517 -> 612 -> 544',flush=True)
 subprocess.run([sys.executable,'-I','-S','-B','-X','int_max_str_digits=0',str(R/'JointFrontier2400/Agents/B/Seal.py')],check=True);print('PASS historical 544 -> 538',flush=True)
