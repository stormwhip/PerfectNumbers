"""Regenerate exact union of accepted receipts per coordinate, not the sum of methods. Inputs verified by commands in report."""
from pathlib import Path
import json,sys
P=Path(__file__).resolve().parent
rf=lambda n:json.loads((P/n).read_bytes())
def run():
 dom=rf('Root31Subrows.json');tree=[rf('Root31'+f+'.json') for f in ('Leaves','Upgrade','Rich','Deep')];vec=[rf('Root31Vector'+f+'.json') for f in ('47_24','25_13')];tab={};n=0
 for h in tree[0]:
  D=set(dom[h]['open'])|set(dom[h]['win']); assert len(D)==dom[h]['direct'];covered=set();parts=[]
  for d in tree:
   old=set(map(int,d[h]));assert not old&covered and old<=D;covered.update(old);parts.append(len(old))
  fl=max(z[h]['floor'] for z in vec); b1={};local={int(k):v for k,v in rf('Root31Ablate.json')[h].items()};assert set(local)==D;assert {e for e,v in local.items() if v is None}<=covered
  for name in ('Packet','Strong'):
   fp=P/f'Root31{name}{h}.json'
   if fp.exists():
    s=json.loads(fp.read_bytes());r={int(k):v for k,v in s['rows'].items()};assert int(h)==s['h'] and set(r)==D
    before=set(covered);covered|={e for e,v in r.items() if v is None};parts.append(len(covered-before));b1[name]=min((v for v in r.values() if v is not None),default=2400);fl=max(fl,b1[name])
    for e,v in r.items():
     if v is not None and local[e] is not None:local[e]=max(local[e],v)
   else:parts.append(0)
  fl=max(fl,min((local[e] for e in D-covered),default=2400));a={'direct':len(D),'counts_by_added_Leaves_Upgrade_Rich_Deep_Packet_Strong':parts,'closed_second':sorted(covered),'remaining_second':sorted(D-covered),'floor':fl,'forest_floors':b1};tab[h]=a;n+=len(covered);print(h,len(D),len(covered),len(D-covered),fl,parts,flush=True)
 print('union',n,'of',sum(v['direct'] for v in tab.values()),flush=True);return tab
if __name__=='__main__':
 assert __debug__;res=run();f=P/'Root31Frozen.json'
 if '--save' in sys.argv:f.write_text(json.dumps(res,indent=1)+'\n',encoding='utf8')
 else:assert json.loads(f.read_bytes())==res
