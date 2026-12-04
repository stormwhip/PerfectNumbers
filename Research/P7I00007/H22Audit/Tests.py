"""Negative tests of the principal coverage and charging guards."""
from pathlib import Path
import sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import Check as C

def bad(f):
 try:f()
 except (AssertionError,ValueError,KeyError):return
 raise AssertionError('accepted invalid claim')

def main():
 assert __debug__
 packet=C.load(Path(sys.argv[1]) if len(sys.argv)>1 else C.up/'Packet.json.gz');proof=C.Check(packet['ecpp'],packet.get('pock',{}));arcs=packet['arcs']
 r=next((b,int(e),n) for b,es in packet['trees'].items() for e,n in es.items() if n[0]=='split' and n[4]);b,e,n=r;rows=((C.Z,e),)
 bad(lambda:proof.walk(b,rows,n[:4]+[n[4][1:]],arcs));bad(lambda:proof.walk(b,rows,['conflict'],arcs));bad(lambda:proof.walk(b,rows,['forest',n[1]+[n[1][0]],n[2]],arcs));bad(lambda:proof.walk(b,rows,['forest',n[1],[-1]],arcs))
 # 2M-1 is 1 mod 4 since M is odd. Its primality isn't relevant to the
 # conservative test: when it could be a factor we must NOT reserve it twice.
 assert not C.ordinary(C.Q) and C.ordinary(C.Q-2) and C.q_free(C.Q-1) and not C.q_free(C.Q) and not C.q_free(3*C.Q)
 print('PASS: omitted branch, false conflict, duplicate root, bad arc, Euler overlap guards')
if __name__=='__main__':main()
