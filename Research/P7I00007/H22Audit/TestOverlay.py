"""Small-support lookahead, including intentionally unsound deductions."""
from pathlib import Path
import sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Overlay as O

def main():
 assert __debug__
 C,L=O.C,O.L;fixed=dict(C.rootrows+((C.Z,6),));z={3:1,13:1};ban={5,19}
 assert L.excludes(fixed,z,ban,extra=[11]);assert not L.excludes(fixed,{3:1},ban,extra=[13]);assert not L.excludes(fixed,z,ban)
 try:L.verify_deductions(fixed,{3:1},ban,ban|{13})
 except AssertionError:pass
 else:raise AssertionError('forged exclusion of 13 accepted')
 # Removing a branch of a covers-all support dichotomy is not permitted.
 packet=C.load(C.up/'Packet.json.gz');v=O.SupportCheck(packet['ecpp'],packet.get('pock',{}))
 try:v.walk('3',((C.Z,6),),['support',13,['open']])
 except AssertionError:pass
 else:raise AssertionError('one-sided support case accepted')
 print('PASS: valid and invalid small-support bans, undetermined root, missing support branch')
if __name__=='__main__': main()
