"""Three negative tests on actual h6 packet nodes; never rewrite the packet."""
import sys,json,gzip
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H));import CheckH6 as V
r=json.loads(gzip.decompress((H/'Packet.json.gz').read_bytes()))

def reject(b,rows,t):
 try:V.walk(b,rows,t,dict(opens=0,conflict=0,forest=0,split=0))
 except (AssertionError,ValueError):return
 raise AssertionError('false promotion accepted')

def setup(i,j):return [(7,18),(V.P,6),(V.A,i),(V.Y,j)]
i,j,t=next(v for v in r['3'] if len(v[2])==4 and len(v[2][3])>0)
reject('3',setup(i,j),t[:3]+[t[3][1:]])  # drop one surviving exponent
reject('3',setup(i,j),'conflict')  # assert impossible exact prefix without proof
reject('3',setup(i,j),[t[0]+[19],t[1]]) # banned / unforced root
print('Rejected omitted exponent, spurious conflict and illegal root.')
