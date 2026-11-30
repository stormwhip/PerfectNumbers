"""Search disjoint real support subcells and persist only verified integer dual weights."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));from Grid230 import *
if __name__=='__main__':
 sys.set_int_max_str_digits(0);ps=tuple(map(int,sys.argv[1].split(',')));m=int(sys.argv[2]);w=json.loads((H/'Grid230Warm.json').read_bytes());q=9+(m<<4);v,ww=calc(mask=q,w=w,rounds=int(sys.argv[3]) if len(sys.argv)>3 else 15,small=ps,mode='brac23',head=112);print('result',ps,m,(len(str(v))-1)//8,len(ww),flush=True);(H/f'GridTruth-{sys.argv[1]}-{m}.json').write_text(json.dumps({'small':ps,'subset':m,'W':ww,'floor':(len(str(v))-1)//8}))
