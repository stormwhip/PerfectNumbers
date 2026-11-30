"""Final union over three exact positive domains: 296 core, 24 grown, and named-3-output endpoint packet. Receipt data can only drop coverage; the frozen endpoints are individually reproved."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent));from Reroot import A,configure,H
from Single3 import calc
from SingleVerify import verify as base
from SingleGrowCheck import check
if __name__=='__main__':
 assert __debug__;deep='--full' in sys.argv;old=base(deep);grown=json.loads((H/'CertifiedRest.json').read_bytes())['712'];packet=json.loads((H/'LastSingle.json').read_bytes());assert set(grown)<=set(old[6]);assert set(map(int,packet))<=set(old[6])-set(grown);configure('NextBank.json','NextChains.json')
 if deep:
  for h in grown:check(h)
 for k,w in packet.items():assert calc(int(k))==w;print('SMALL3',k,w,flush=True)
 res=sorted(set(old[6])-set(grown)-set(map(int,packet)));rem=len(old[2])+len(res)+len(old[10]);print('final j6 positive',res,'total covered',835-rem,'remain',rem,'plus 3-absent at j=2',flush=True)
